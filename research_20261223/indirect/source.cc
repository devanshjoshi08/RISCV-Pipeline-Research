// Match indirect dispatch targets to load addresses with earlier observed labels.
// Address-available oracle and delayed predictor controls. Never read the current
// label before prediction. Actual dependency identities are diagnostic oracles.
#include "../frontend/edges.h"
#include "ittage.h"
#include <deque>
#include <cassert>
using namespace std;
static IPREDICTOR ip;
struct Raw{u64 pc;u8 br,take,d[2],s[4];u64 dst[2],src[4];};
static_assert(sizeof(Raw)==64);
struct Load{u64 ea=0,pc=0;u32 seq=0;};
struct Chain{Load now,prev;};
struct Target{u64 pc=0,y=0;};
struct Mode{u64 next=0;int trust=0;
    void train(u64 v){if(trust>0&&next!=v)--trust;else next=v,trust=min(trust+1,7);}
    u64 get()const{return trust>0?next:0;}
};
#ifdef LINK_TEST
#include "links.h"
#endif
struct Site{
    u64 last=0,d=0;int agree=0,pending=0;
    unordered_set<u64> seen;
    u64 stride()const{return agree>=2?last+(pending+1)*d:0;}
    void add(u64 val){--pending;if(val-last==d)agree++;else d=val-last,agree=1;last=val;}
};
struct Train{u32 n;u64 pc,target,ea,parent;};
struct Counts{
#define FS(F) F(n) F(miss) F(no_ea) F(direct) F(older8) F(older32) F(older64) F(newtarget) F(newpair) F(offsite) F(exact) F(exact_xpc) F(exact_newpair) F(exact_wrong) F(exact_hurt) F(exact_old) F(guessable) F(guessable_fix) F(guessable_hurt) F(parent) F(parent_xpc) F(parent_old) F(parent_hurt) F(code_seen) F(code_other) F(sameEA) F(per_pc) F(perpc_hurt) F(first_target)
#define FIELDS(k) long k=0;
    FS(FIELDS)
    void print(string name,u64 pc,int kind,int len,bool header=false){
        if(header)cout<<"trace,pc,kind,measured";else cout<<name<<",0x"<<hex<<pc<<dec<<","<<kind<<","<<len;
#define INFO(k) if(header)cout<<"," #k;else cout<<','<<k;
        FS(INFO)
        cout<<'\n';
    }
};
int main(int argc,char**argv){
    assert(argc==5);
#ifdef LINK_TEST
    Links links;
    if(string(argv[1])=="header"){links.report("",0,true);return 0;}
#else
    if(string(argv[1])=="header"){Counts().print("",0,7,0,true);return 0;}
#endif
    int length=atoi(argv[3]),width=atoi(argv[4]);constexpr int lag=64;
    auto v=read_edges(argv[1]);size_t idx=0;
    array<Chain,256> regs{};deque<Train> queue;
    map<pair<u64,int>,Counts> cnt;
    for(int k:{int(NONE),int(ICALL),int(IJMP)})cnt[{0,k}]=Counts{};
    unordered_map<u64,Target> last;
    unordered_map<u64,Mode> parent,perpc;
    unordered_map<u64,Site>sites;
    unordered_set<u64>seenCODE,seenY;
    alignas(8) unsigned char raw[512];
    u32 n=0;
    while(fread(raw,1,width,stdin)==size_t(width)){
        Raw r;memcpy(&r,raw,64);
        if(n==u32(length)){++n;break;}
        bool edge=idx<v.size()&&n==v[idx].id;
        if(edge&&v[idx].broken)regs.fill({});
        Chain in{};
        for(u8 j:r.s)if(j&&j!=6&&j!=25&&j!=26&&regs[j].now.seq>=in.now.seq)in=regs[j];
        Chain cur=in;
        if(r.src[0])cur={{r.src[0],r.pc,n},in.now};
        if(edge){
            auto e=v[idx++];assert(e.pc==r.pc);
            if(e.kind==IJMP||e.kind==ICALL){
                while(!queue.empty()&&queue.front().n+lag<=n){
                    auto z=queue.front();queue.pop_front();
                    sites[z.pc].add(z.ea);
                    if(z.ea){
                        last[z.ea]={z.pc,z.target};perpc[mix(z.pc)^z.ea].train(z.target);
                    }
                    if(z.parent)parent[mix(z.pc)^z.parent].train(z.target);
                }
                u64 base=ip.GetPrediction(e.pc);auto&s=sites[e.pc];
#ifdef LINK_TEST
                int category=ip.HitBank<=0?0:(ip.itable[ip.HitBank][ip.GI[ip.HitBank]].ctr>0?2:1);
                auto trial=links.predict(n,e.pc,base,category);
                links.observe(trial,e.next,cur.now.ea);
#endif
                u64 a=cur.now.ea,b=cur.prev.ea;
                Target t=a?last[a]:Target{};
                u64 pp=b?parent[mix(e.pc)^b].get():0;
                u64 local=a?perpc[mix(e.pc)^a].get():0;
                bool guessed=a&&(a==s.last||a==s.stride());
                int age=n-cur.now.seq,pre=n-cur.prev.seq;
                u64 y=e.next;bool wrong=base!=y;
                bool fresh=!s.seen.count(y),novel=!seenY.count(y);
                if(n>=500000)for(auto key:{pair<u64,int>{0,NONE},{0,e.kind},{e.pc,e.kind}}){
                    auto &z=cnt[key];z.n++;z.miss+=wrong;
                    if(!wrong){
                        z.exact_hurt+=t.y&&t.y!=y;
                        z.guessable_hurt+=guessed&&t.y&&t.y!=y;
                        z.parent_hurt+=pp&&pp!=y;
                        z.perpc_hurt+=local&&local!=y;
                        continue;
                    }
                    z.no_ea+=!a;z.direct+=bool(r.src[0]);
                    z.older8+=a&&age>=8;z.older32+=a&&age>=32;z.older64+=a&&age>=64;
                    z.newtarget+=novel;z.newpair+=fresh;z.offsite+=fresh&&!novel;
                    z.exact+=t.y==y;z.exact_xpc+=t.y==y&&t.pc!=e.pc;z.exact_newpair+=t.y==y&&fresh;
                    z.exact_wrong+=t.y&&t.y!=y;
                    z.exact_old+=t.y==y&&age>=lag;
                    z.guessable+=guessed;z.guessable_fix+=guessed&&t.y==y;
                    z.parent+=pp==y;z.parent_xpc+=pp==y&&fresh;z.parent_old+=pp==y&&pre>=lag;
                    z.code_seen+=seenCODE.count(y);z.code_other+=novel&&seenCODE.count(y);
                    z.sameEA+=a&&a==s.last;z.per_pc+=local==y;z.first_target+=s.seen.empty();
                }
                queue.push_back({n,e.pc,y,a,b});
                s.pending++;s.seen.emplace(y);seenY.emplace(y);
                ip.UpdatePredictor(e.pc,y);
            }else if(e.kind==JMP||e.kind==CALL||e.kind==RET)ip.TrackOtherInst(e.pc,e.next);
            if(e.taken)seenCODE.insert(e.next);
        }
        for(u8 j:r.d)if(j&&j!=6&&j!=26)regs[j]=cur;
        ++n;
    }
    assert(idx==v.size()&&(n==u32(length+1)||n==u32(length)));
    cout<<"stream,"<<length<<",ok\n";
#ifdef LINK_TEST
    links.report(argv[2],length-500000);
#else
    for(auto&[key,c]:cnt)if(!key.first||c.miss>=80)c.print(argv[2],key.first,key.second,length-500000);
#endif
}
