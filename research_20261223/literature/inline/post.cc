#include "../../frontend/edges.h"
#include <cassert>
using namespace std;
struct Counter {
    long packets=0,bad=0,calls=0,rets=0,match=0,tail=0;
    long leaf=0,one=0,direct=0,only=0,resume=0,shortpair=0;
    long gen[4]{},tails[4]{},stack[4]{},extra[4]{},cost[4]{};
    long forecast=0,good=0,recall=0,paired=0;
};
constexpr int cap[]={1,4,8,16};
constexpr u64 none=~u64{0};
struct Recent{
    u64 q[16]{};int n=0;
    int step(u64 tag){
        int i=0;while(i<n&&q[i]!=tag)++i;
        bool hit=i<n;int out=hit?i:999;
        if(!hit)n=min(16,n+1);
        i=min(i,15);
        for(;i>0;--i)q[i]=q[i-1];
        q[0]=tag;
        return out;
    }
};
struct Frame{Edge call;int pos;bool direct,expect;u64 pred;};
struct Profile {int conf=0;u64 retpc=none;};
void run(const vector<Edge>&v,int shift,bool other,const char*name,u32 stop){
    const u32 start=500000;
    Counter s;
    Recent all;
    u64 callstack[4][16];for(auto &q:callstack)fill(begin(q),end(q),none);
    int head=0;
    vector<Frame> frames;unordered_map<u64,Profile> known;
    int last=-1;
    for(int i=0;i<int(v.size());++i){
        auto&e=v[i];if(!e.taken)continue;
        const bool roi=e.id>=start;
        u64 from=e.start>>shift,to=e.pc>>shift;
        bool gap=e.broken||from>to||to-from>1024;
        if(gap){
            frames.clear();head=0;for(auto &q:callstack)fill(begin(q),end(q),none);last=-1;
            if(roi)s.bad++;
            from=to;
        }
        for(u64 x=from;x<=to;++x){
            int r=all.step(x);
            if(roi){
                ++s.packets;
                for(int k=0;k<4;k++)s.gen[k]+=r<cap[k];
            }
        }
        if(e.kind==CALL||e.kind==ICALL||(other&&e.kind==OTHER)){
            if(roi)s.calls++;
            auto &pf=known[e.next];
            bool direct=e.kind==CALL;
            frames.push_back({e,i,direct,pf.conf>=2,pf.retpc});
            for(int k=0;k<4;k++)callstack[k][head%cap[k]]=to;
            head=(head+1)%16;
        }else if(e.kind==RET){
            if(roi)s.rets++;
            head=(head+15)%16;
            if(frames.empty()){last=i;continue;}
            auto f=frames.back();frames.pop_back();
            bool valid=e.next>f.call.pc&&e.next-f.call.pc<=15;
            bool tail=valid&&((e.next>>shift)==(f.call.pc>>shift));
            bool leaf=f.pos==last&&valid;
            bool single=leaf&&e.pc>=f.call.next&&((e.pc>>shift)==(f.call.next>>shift));
            bool only=single&&i==f.pos+1;
            bool good=only&&e.pc==f.pred;
            Recent copy=all;
            int reuse=copy.step(e.next>>shift);
            if(roi){
                s.match+=valid;s.tail+=tail;s.leaf+=leaf;s.one+=single;
                s.only+=only;s.direct+=only&&f.direct;
                s.resume+=single&&tail;
                s.shortpair+=only&&tail&&e.id-f.call.id<=5;
                s.forecast+=f.expect&&f.direct;s.good+=f.expect&&f.direct&&good;
                s.recall+=f.expect&&f.direct&&good&&tail;
                s.paired+=f.expect&&f.direct&&good&&tail&&e.id-f.call.id<=5;
                for(int k=0;k<4;++k){
                    if(!tail)continue;
                    auto d=cap[k];
                    bool kept=callstack[k][head%d]==(e.next>>shift);
                    s.extra[k]+=kept&&reuse>=d;
                    s.cost[k]+=kept&&reuse>=16;
                    s.tails[k]+=reuse<d;
                    s.stack[k]+=kept;
                }
            }
            auto &pf=known[f.call.next];
            if(only){
                if(pf.retpc==e.pc)pf.conf=min(3,pf.conf+1);
                else {pf.retpc=e.pc;pf.conf=1;}
            }else pf.conf=0;
        }
        last=i;
    }
    cout<<name<<','<<stop-start<<','<<(1<<shift);
    for(long a:{s.packets,s.bad,s.calls,s.rets,s.match,s.tail,s.leaf,s.one,s.only,s.direct,s.resume,s.shortpair,s.forecast,s.good,s.recall,s.paired})cout<<','<<a;
    for(int k=0;k<4;++k)cout<<','<<s.gen[k]<<','<<s.tails[k]<<','<<s.stack[k]<<','<<s.extra[k]<<','<<s.cost[k];
    cout<<'\n';
}
int main(int argc,char**argv){
    assert(argc==5);
    auto v=read_edges(argv[1]);
    for(int shift:{5,6})run(v,shift,atoi(argv[4]),argv[2],atoi(argv[3]));
}
