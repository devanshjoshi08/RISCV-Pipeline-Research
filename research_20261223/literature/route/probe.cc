// Correct-path lookahead screen. Branch outcomes only define resets for measuring demand miss exposure.
#include "../../frontend/edges.h"
#include <cassert>
#include <climits>
#include <deque>
#include <zlib.h>
#include <algorithm>
#include <array>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
#include "seznec_cbp2025.h"
static CBP2025 bp;
constexpr u64 absent=~u64(0);
struct Set{
    u64 slot[16];
    Set(){fill(begin(slot),end(slot),absent);}
    bool lookup(u64 key,int ways,bool modify=true){
        int i=0;
        while(i<ways&&slot[i]!=key)++i;
        bool hit=i<ways;
        if(modify){
            if(!hit)--i;
            for(;i>0;--i)slot[i]=slot[i-1];
            slot[0]=key;
        }
        return hit;
    }
};
#ifdef INCLUSION
#include "inclusion.hh"
#endif
enum Cause {FLOW,BTB,DIRECTION,INDIRECT,RETURN,DIRECT,GAP,NCAUSE};
const char *causes[]={"flow","btb","dir","ind","ret","direct","gap"};
struct Trigger {
    u64 pc=0,pred=0;
    int packet=-999999,inst=-999999;
    Cause k=FLOW;
    bool seen=false;
    bool trusted=false;
};
struct Opportunity{
    long n=0,first=0,ihit=0,same_pred=0,recent=0;
    long pp1=0,pl1=0,pp4=0,pl4=0,pp8=0,pl8=0,unique=0,known=0;
    long deficit=0,changed=0,lead0=0,lead1=0,lead2=0,lead4=0;
};
struct Last {
    u64 line=absent;
    int gen=-1;
};
struct Footprint {
    Last ls[8]{};
    void put(u64 block,int gen){
        int p=0;
        while(p<7&&ls[p].line!=block)++p;
        for(;p>0;--p)ls[p]=ls[p-1];
        ls[0]={block,gen};
    }
};
struct Layout{
    const char* name;
    int user,high,ways;
    vector<Set> tlb=vector<Set>(16);
    u64 lastpage=absent;
    unordered_set<u64> pages;
    unordered_map<u64,Footprint> prior;
    Opportunity cost[NCAUSE][2]{};
    Layout(const char*name,int u,int h,int w):name(name),user(u),high(h),ways(w){}
    int bits(u64 va)const{return va>>63?high:user;}
    u64 tag(u64 va)const{return ((va>>bits(va))<<1)|(bits(va)==21);}
    void observe(u64 ip,int n,int packet,bool ihit,const Trigger&t,bool active){
        const auto pg=tag(ip);
        if(lastpage==pg)return;
        lastpage=pg;
        if(tlb[(pg>>1)&15].lookup(pg,ways))return;
        bool cold=pages.insert(pg).second;
        const int lead=packet-t.packet;
        Cause cause=lead<8?t.k:FLOW;
        auto &c=cost[cause][ip>>63];
        const u64 key=t.pc;
        int page=9,line=9;
        if(cause!=FLOW&&cause!=GAP){
            auto &history=prior[key];
            int rank=0;
            for(auto e:history.ls){
                if(e.line==absent||e.gen>=t.inst)continue;
                ++rank;
                if(tag(e.line<<6)==pg) page=min(page,rank);
                if(e.line==(ip>>6)) line=min(line,rank);
            }
            history.put(ip>>6,n);
        }
        if(!active)return;
        c.n++;c.first+=cold;c.ihit+=ihit;
        if(cause==FLOW||cause==GAP)return;
        c.same_pred+=t.pred!=absent&&tag(t.pred)==pg;
        c.known+=t.seen;c.recent+=t.trusted;
        c.pp1+=page==1;c.pl1+=line==1;c.pp4+=page<=4;c.pl4+=line<=4;c.pp8+=page<=8;c.pl8+=line<=8;
        c.unique+=page<=4&&line>4;
        c.deficit+=max(0,8-lead);c.changed+=(page<=4&&line>4)*max(0,8-lead);
        c.lead0+=lead==0;c.lead1+=lead<=1;c.lead2+=lead<=2;c.lead4+=lead<=4;
    }
    void dump(const char *bench,int inst,int resets[NCAUSE])const{
        for(int k=0;k<NCAUSE;k++)for(int h=0;h<2;++h){
            auto &s=cost[k][h];
            cout<<bench<<','<<name<<','<<inst<<','<<causes[k]<<','<<h<<','<<resets[k];
            for(long x:{s.n,s.first,s.ihit,s.same_pred,s.recent,s.pp1,s.pl1,s.pp4,s.pl4,s.pp8,s.pl8,s.unique,s.known,s.deficit,s.changed,s.lead0,s.lead1,s.lead2,s.lead4})cout<<','<<x;
            cout<<'\n';
        }
    }
};
struct Pred {u64 serial,pc,next;u32 n;bool y,p;};
struct Record {u64 ip;u8 rest[56];};
struct Indirect {
    u64 last=absent;
    array<u64,4> prev{absent,absent,absent,absent};
};
int main(int argc,char**argv){
    assert(argc==6);
    auto edges=read_edges(argv[2]);
    gzFile f=gzopen(argv[1],"rb");assert(f);
    const u32 warm=atoi(argv[4]),stop=atoi(argv[5]);
    Record ibuf[4096];
    const u32 delay=64;
    deque<Pred> pend;
    auto drain=[&](u32 n){
        while(!pend.empty()&&pend.front().n+delay<=n){
            auto p=pend.front();pend.pop_front();bp.update(p.serial,0,p.pc,p.y,p.p,p.next);
        }
    };
    vector<Set> ic(64),btb(2048);
    Layout cfg[]={{"base",12,12,4},{"wide",12,12,8},{"huge_hi",12,21,4},{"huge",21,21,4}};
    unordered_map<u64,Indirect> targets;
    vector<u64> ras;
    u64 last=absent;int packet=0,slots=0,resets[NCAUSE]={};
    u32 cursor=0;
    bool jump=false;
    Trigger trigger;
#ifdef INCLUSION
    Inclusion alt;
#endif
    for(u32 n=0;n<stop;++n){
        if(n%4096==0){
            int bytes=min(4096u,stop-n)*sizeof(Record);
            int r=gzread(f,ibuf,bytes);
            if(r!=bytes)throw runtime_error("truncated");
        }
        u64 ip=ibuf[n%4096].ip;
        bool gap=n&&ip-last>15&&!jump;
        if(jump||gap||ip/32!=last/32||slots>=6){++packet;slots=0;}
        ++slots;
        if(gap){
            trigger={ip,absent,packet,int(n),GAP,false,false};
            if(n>=warm)resets[GAP]++;
        }
        if(ip/64!=last/64){
#ifdef INCLUSION
            alt.step(ip,packet-trigger.packet<8&&trigger.k!=FLOW&&trigger.k!=GAP,n>=warm);
#else
            bool hit=ic[(ip>>6)&63].lookup(ip>>6,8);
            for(auto&c:cfg)c.observe(ip,n,packet,hit,trigger,n>=warm);
#endif
        }
        jump=false;last=ip;
        if(cursor>=edges.size()||edges[cursor].id!=n)continue;
        auto e=edges[cursor++];
        assert(e.pc==ip);
        jump=e.taken;
        drain(n);
        u64 pc=e.pc<<2,next=e.next<<2;
        bool pred=true;
        if(e.kind==COND){
            pred=bp.predict(cursor,0,pc);
            bp.history_update(cursor,0,pc,1,e.taken,next);
            pend.push_back({cursor,pc,next,n,bool(e.taken),pred});
            if(pred!=jump)drain(UINT_MAX);
        }else bp.TrackOtherInst(pc,(e.kind==IJMP||e.kind==ICALL||e.kind==RET)?2:0,true,next);
        auto &state=targets[ip];
        bool hit=btb[mix(ip)%btb.size()].lookup(ip,4,jump);
        u64 guessed=state.last;
        bool ras_ok=false;
        if(e.kind==RET&&!ras.empty()){
            guessed=ras.back();ras.pop_back();
            ras_ok=e.next>guessed&&e.next-guessed<=15;
        }
        if(e.kind==ICALL||e.kind==CALL){
            if(ras.size()==64)ras.erase(ras.begin());
            ras.push_back(ip);
        }
        bool prior=find(state.prev.begin(),state.prev.end(),e.next)!=state.prev.end();
        Cause why=FLOW;
        if(!hit){
            guessed=absent;
            if(jump)why=BTB;
        }else if(e.kind==COND&&pred!=jump){
            why=DIRECTION;
            if(jump)guessed=ip+1;
        }else if(jump&&!ras_ok&&guessed!=e.next){
            why=e.kind==RET?RETURN:(e.kind==IJMP||e.kind==ICALL)?INDIRECT:DIRECT;
        }
        if(why!=FLOW){
            trigger={ip,guessed,packet+1,int(n),why,state.last!=absent,prior};
            if(n>=warm)resets[why]++;
        }
        if(jump){
            state.last=e.next;
            auto&v=state.prev;
            auto p=find(v.begin(),v.end(),e.next);if(p==v.end())p--;
            rotate(v.begin(),p,p+1);v[0]=e.next;
        }
    }
    drain(UINT_MAX);
#ifdef INCLUSION
    alt.dump(argv[3],stop-warm);
#else
    for(auto&c:cfg)c.dump(argv[3],stop-warm,resets);
#endif
    gzclose(f);
}
