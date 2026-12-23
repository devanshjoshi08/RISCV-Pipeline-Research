// Screening only. Instruction-time lower bound with correct-path execution, program-order
// cache state, unlimited issue, finite ROB, width-limited rename and retirement.
#include "trace.hh"
#include "sparse.hh"
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <memory>
#include <map>
#include <vector>
using namespace std;
struct Cache {
    struct Line{ U id=~0ULL;int age=0,ready=0;};
    vector<array<Line,8>> data;
    explicit Cache(int sets):data(sets){}
    Line& line(U id){
        auto&s=data[id%data.size()];
        Line* lf=&s[0];
        for(auto&l:s){
            if(l.id==id)return l;
            if(l.age<lf->age)lf=&l;
        }
        return *lf;
    }
    int lookup(U id,int t){auto&l=line(id);if(l.id!=id)return -1;l.age=t;return l.ready;}
    void fill(U id,int t,int ready){line(id)={id,t,ready};}
};
struct Timing {
    int ren=0,issue=0,done=0,ret=0;
    int cert=0,strict=0,loose=0;
    bool cut=false;
};
struct Obs {
    int producer=0,consumer=0; U value=0;
};
enum Mode{BASE,ATR,ATRPC,ATRPC_STRICT,LOC,LOC_STRICT,LOC_LAX,B8,B16,B32,B64,B32_STRICT,CUT32,B32_ALIGNED,B32_SIMPLE,SPEC,NARROW,DELTA,COMBO,COMBO_NOPC,COMBO_ONLY,COMBO_STRICT,DELTA_ALL,PRI,PRI_PLUS,MAX16,NMODE};
const char* names[NMODE]={"base","atr","atrpc","atrpc_strict","loc","loc_strict","loc_lax","b8","b16","b32","b64","b32_strict","cut32","b32_aligned","b32_simple","spec","narrow","delta","combo","combo_nopc","combo_only","combo_strict","delta_all","pri","pri_plus","max16"};
struct Stat{
    U earlier=0, saved=0, dest=0;
    vector<int> diff;
    Stat(){diff.reserve(1000000);}
    void charge(int re,int rel,int ret,bool score){
        assert(re<rel && rel<=ret);
        if(int(diff.size())<=rel)diff.resize((rel+2048)&~1023);
        diff[re]++;diff[rel]--;
        if(score){dest++;earlier+=rel<ret;saved+=ret-rel;}
    }
    void report(int start,int end,const vector<int>&ref,int threshold){
        map<int,int> hist;U total=0,over=0,above=0,highsum=0;
        int occ=32,hi=0;
        for(int i=0;i<end;i++){
            occ+=diff[i];if(i<start)continue;
            hist[occ]++;total+=occ;hi=max(hi,occ);over+=occ>threshold;
            if(ref[i]>threshold){above++;highsum+=occ;}
        }
        int p99=0,cum=0;
        for(auto&[o,n]:hist){cum+=n;if(cum*100ULL>=(end-start)*99ULL){p99=o;break;}}
        cout<<','<<dest<<','<<earlier<<','<<saved<<','<<double(total)/(end-start)<<','<<p99<<','<<hi<<','<<over<<','<<above<<','<<(above?double(highsum)/above:0)<<'\n';
    }
};
int main(int argc,char**argv){
    assert(argc==8);
    Source f(argv[1]);Rec r;
    int n=atoi(argv[3]),warm=atoi(argv[4]),rob=atoi(argv[5]),width=atoi(argv[6]),gshare=atoi(argv[7]);
    assert(warm>0&&warm<n&&width>0&&rob>width);
    vector<Timing> e(n+1);
    Obs reg[Regs]{};
    struct Store{U word=~0ULL;int ready[8]{};};
    vector<Store> st(1<<15);
    Cache l1(64),l2(1024),l3(16384);
    array<B,16384> pred;pred.fill(1);U hist=0;
    int hold=0,pcert=0,pstrict=0,laststore=0,lastload=0,lastcut=0;
    int miss=0,l1miss=0,l2miss=0,l3miss=0,load=0,gap=0,stAlias=0;
    Stat s[NMODE];U next=0; Sparse sparse;const bool collect=getenv("SPARSE")!=nullptr;
    for(int i=1;i<=n;i++){
        assert(f.read(r));
        auto&cur=e[i];
        if(next&&next!=r.pc){
            hold=max(hold,e[i-1].ret+1);gap++;lastcut=i-1;lastload=laststore=hold;
            for(auto&x:reg)x={};
        }
        next=r.target;
        const bool active=i>warm;
        cur.ren=max({hold,e[i-1].ren,e[max(0,i-width)].ren+1,e[max(0,i-rob)].ret});
        int issue=cur.ren+3;
        for(int j=0;j<r.nin;j++)if(r.in[j]<65)issue=max(issue,e[reg[r.in[j]].producer].done);
        bool bypass=false;
        if(r.kind==1){
            for(int b=0;b<r.size;b++){
                U a=r.ea+b;
                auto&x=st[(a>>3)&(st.size()-1)];
                if(x.word==a>>3 && x.ready[a&7]>issue){issue=x.ready[a&7];bypass=true;}
            }
        }
        if(r.kind==2){
            for(int b=0;b<r.size;b++){
                U a=r.ea+b;
                auto&x=st[(a>>3)&(st.size()-1)];
                if(x.word!=a>>3){if(x.word!=~0ULL)stAlias+=1;x=Store{};x.word=a>>3;}
                x.ready[a&7]=issue+1;
            }
        }
        cur.issue=issue;
        cur.done=issue+(r.kind==6?4:r.kind==7?3:1);
        if(r.kind==1||r.kind==2){
            U id=r.ea>>6;int ready=l1.lookup(id,i),lat=4;
            load+=r.kind==1&&active;
            if(ready<0){
                l1miss+=r.kind==1&&active;
                ready=l2.lookup(id,i);lat=13;
                if(ready<0){
                    l2miss+=r.kind==1&&active;
                    ready=l3.lookup(id,i);lat=42;
                    if(ready<0){
                        l3miss+=r.kind==1&&active;
                        ready=0;lat=170;l3.fill(id,i,issue+lat);
                    }
                    l2.fill(id,i,max(ready,issue+lat));
                }
                l1.fill(id,i,max(ready,issue+lat));
            }
            if(r.kind==1)cur.done=bypass?issue+4:max(ready,issue+lat);
        }
        cur.ret=max({cur.done+1,e[i-1].ret,e[max(0,i-width)].ret+1});
        if(r.kind==3){
            auto&ct=pred[((r.pc>>2)^hist)&(pred.size()-1)];
            if(((ct>=2)!=bool(r.taken))&&gshare){hold=max(hold,cur.done+12);miss+=active;}
            if(r.taken)ct=min<int>(3,ct+1);else ct=max<int>(0,ct-1);
            hist=(hist<<1)|r.taken;
        }
        for(int j=0;j<r.nin;j++)if(r.in[j]!=65){
            auto&x=reg[r.in[j]];x.consumer=max(x.consumer,issue+1);
        }
        cur.cut=r.br()||r.kind==1||r.kind==2||r.kind==6||r.kind==7;
        if(cur.cut){
            cur.cert=cur.strict=cur.loose=cur.done+1;
            if(r.kind==1){cur.cert=max({cur.cert,laststore,lastload});cur.strict=cur.ret;lastload=max(lastload,issue+2);}
            if(r.kind==2){laststore=max(laststore,issue+2);cur.cert=max(cur.cert,laststore);cur.strict=cur.cert;}
            lastcut=i;
        }
        pcert=max(pcert,cur.cert);
        pstrict=max(pstrict,cur.strict);
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65){
            int d=r.out[j];auto&x=reg[d];
            if(d<32){
                int p=x.producer;
                assert(!p||p<i);
                int limit=cur.ret;
                int free=min(limit,max({x.consumer,cur.ren+1,e[p].done+1}));
                int atr=p&&p>=lastcut?free:limit;
                int g=min(atr,max(free,pcert)),strict=min(atr,max(free,pstrict));
                if(collect)sparse.collect(p,free,g,limit,x.value,max(x.consumer,e[p].done+1)>cur.ren+1);
                int local=free,local_s=free,local_l=free,all=free,all_s=free;
                if(!p||i-p>128){local=g;local_s=strict;local_l=g;all=all_s=limit;}
                else for(int k=p+1;k<=i;k++){
                    auto&q=e[k];
                    local=max(local,q.cert);local_s=max(local_s,q.strict);local_l=max(local_l,q.loose);
                    all=max(all,max(q.cert,q.done+1));all_s=max(all_s,max(q.strict,q.done+1));
                }
                int ar[NMODE];ar[BASE]=limit;ar[ATR]=atr;ar[ATRPC]=g;ar[ATRPC_STRICT]=strict;
                ar[LOC]=min(g,local);ar[LOC_STRICT]=min(strict,local_s);ar[LOC_LAX]=min(g,local_l);
                ar[B8]=min(g,i-p<8?all+2:limit);ar[B16]=min(g,i-p<16?all+2:limit);
                ar[B32]=min(g,i-p<32?all+2:limit);ar[B64]=min(g,i-p<64?all+2:limit);
                ar[B32_STRICT]=min(strict,i-p<32?all_s+2:limit);
                ar[CUT32]=min(g,i-p<32?local+2:limit);
                ar[B32_ALIGNED]=min(g,(i-1)/32==(p-1)/32?all+2:limit);
                ar[B32_SIMPLE]=min(limit,(i-p<32&&p)?all+2:limit);
                ar[SPEC]=free;
                const U v=r.v[j].lo,ov=x.value,dd=v-ov;
                bool source=find(r.in,r.in+r.nin,d)!=r.in+r.nin;
                bool narrow=p&&ov<256;
                bool delta=p&&(dd<128||dd>=U(-128));
                bool observe=delta&&source&&r.kind==0;
                int absval=narrow?free+2:limit;
                int difval=observe?max(free,cur.done+1)+2:limit;
                int anydif=delta?max(free,cur.done+1)+2:limit;
                int combo=min({absval,difval,limit});
                ar[NARROW]=min(g,absval);
                ar[DELTA]=min(g,difval);
                ar[COMBO]=min(g,combo);
                ar[COMBO_NOPC]=min(atr,combo);
                ar[COMBO_ONLY]=combo;
                ar[COMBO_STRICT]=min(strict,combo);
                ar[DELTA_ALL]=min(g,min(absval,anydif));
                // Limited PRI: assumes a perfect pre-existing table for narrow values,
                // retains a tag until all consumers issue, no charged delay, no
                // extra occupancy reduction for not-yet-overwritten destinations.
                ar[PRI]=narrow?free:g;
                ar[PRI_PLUS]=min(ar[PRI],difval);
                ar[MAX16]=min(g,p&&ov<65536?free+2:limit);
                
                assert(ar[LOC]<=g && g<=atr && ar[LOC]<=ar[B32] && ar[B32]<=ar[B16]&&ar[B16]<=ar[B8]);
                for(int m=0;m<NMODE;m++)s[m].charge(cur.ren,ar[m],cur.ret,active);
            }
            x={i,0,r.v[j].lo};
        }
    }
    int begin=e[warm+1].ren,end=e[n].ren+1;
    if(collect){sparse.observe(argv[2],begin,end);return 0;}
    for(auto&z:s)if(int(z.diff.size())<end)z.diff.resize(end);
    vector<int> ref(end);int occ=32;
    for(int t=0;t<end;t++){occ+=s[ATRPC].diff[t];ref[t]=occ;}
    for(int m=0;m<NMODE;m++){
        cout<<argv[2]<<','<<rob<<','<<width<<','<<gshare<<','<<n-warm<<','<<end-begin<<','<<gap<<','<<load<<','<<l1miss<<','<<l2miss<<','<<l3miss<<','<<miss<<','<<stAlias<<','<<names[m];
        s[m].report(begin,end,ref,128);
    }
}
