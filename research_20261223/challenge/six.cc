// Independent replay of branch allocation masks. No upstream predictor code.
// The opponent test uses actual captured contexts at retirement, rather than
// recovering earlier suffixes by shifting the current register as in guard.cc.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <unordered_map>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;using I=uint32_t;using B=uint8_t;
constexpr int LOG[6]={7,7,8,8,7,7};
constexpr int TAG[6]={7,7,8,8,9,9};
constexpr U low(int n){return n<64?(1ULL<<n)-1:~U{};}
U mix(U x){
    x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;
    x^=x>>27;x*=0x94d049bb133111ebULL;
    return x^(x>>31);
}
unsigned compress(U x,int bits,int rot){
    unsigned r=0;
    for(int j=0;j<64;j+=bits)r^=(x>>j)&low(bits);
    return ((r<<rot)|(r>>(bits-rot)))&low(bits);
}
struct Pip{U pc;I fetch,execute,n,flags;};
struct Edge{U pc,dst,start;I n;B kind,taken,broken,pad;};
static_assert(sizeof(Pip)==24&&sizeof(Edge)==32);
struct Record{
    U pc,gh,path,fingerprint;
    I n,fetch,ready;
    bool taken;
    int base;
    uint16_t row[6],tag[6];
};
struct Stream{
    U gh=0,path=0;
    vector<Record> input;
    void insert(U pc,I n,I f,I d,bool y,bool x86){
        U p=x86?pc:pc/4;
        Record e{pc,gh,path,mix(pc),n,f,d,y,int(p%2048),{},{}};
        if(!input.empty())assert(f>=input.back().fetch&&n>input.back().n);
        for(int b=0;b<6;b++){
            U g=gh&low(2<<b),q=path&low(2<<b);
            U row=(p/4)^compress(g,LOG[b],0)^compress(q,LOG[b],1);
            U tag=(p>>(LOG[b]+2))^compress(g,TAG[b],0)^compress(q,TAG[b],2);
            e.row[b]=4*(row&low(LOG[b]))+p%4;e.tag[b]=tag&low(TAG[b]);
        }
        input.push_back(e);
        gh=(gh<<1)|y;path=(path<<1)|(e.fingerprint&1);
    }
    Stream(const char*file,string mode){
        FILE*f=fopen(file,"rb");assert(f);
        if(mode=="pip"){
            Pip a;while(fread(&a,sizeof(a),1,f))insert(a.pc,a.n,a.fetch,a.execute+2,a.flags&1,false);
        }else{
            Edge a;while(fread(&a,sizeof(a),1,f))if(a.kind==2)insert(a.pc,a.n+1,a.n/4,a.n/4+16,a.taken,true);
        }
        assert(feof(f)&&fclose(f)==0&&!input.empty());
    }
};
int sat(int n,int d,int mx){return clamp(n+(d?1:-1),0,mx);}
struct Entry{int tag=-1,state=0,utility=0;};
struct Flight{
    int provider=-1,ctr=0,utility=0,options=0,coin=0;
    bool forecast=false,second=false,base=false,selector=false,tag_alt=false;
};
struct Stats{
    long total=0,errors=0,possible=0,numalloc=0,denied=0,switched=0,stale=0,disagree=0,selected=0,alias=0;
    long dist[6]{};
};
enum Policy{BASE,ALL,SKIP,PICK,BOTH,LAST,ANON,SHALLOW,DEEP,REP,EXACT,OVERLAP,DISJOINT,NOPC_OVERLAP,RECENT_OPP,SAME,EITHER,ASAME,AEITHER,DELAY1,DELAY16,PCDELAY,DIR,PATH,PC4,COMPARE8,COMPARE16,N};
constexpr const char* names[]={"base","all32","suppress","select","both","latest","anon","shortest","deeper","repeat","exactpc","overlap","disjoint","blindperiod","opp","same","either","blind_s","blind_b","delay1","delay16","pcdelay","dir","path","pc4","window8","window16"};
struct CPU{
    Entry mem[6][1024];int bim[2048]{},selector[256]{};
    int period=0,variant;
    Policy policy;
    Stats s;
    struct History{int count=0;unsigned recent[16]{};};
    History bins[7][64]{};
    unordered_map<U,int> last_threshold;
    int delayed(const Record& r,const Flight&p,int cut){
        if(policy==PCDELAY){
            auto [slot,new_pc]=last_threshold.emplace(r.pc,0);
            int out=slot->second;slot->second=cut;return out;
        }
        int k=policy==DELAY1?1:16;
        auto &h=bins[1+p.provider][p.options];
        int idx=h.count++%(k);
        int old=h.recent[idx];h.recent[idx]=cut;return old;
    }
    CPU(int v,Policy p):variant(v),policy(p){fill(begin(bim),end(bim),1);}
    void time(I cyc){
        while(unsigned(period)<cyc/2048){
            ++period;
            for(int b=0;b<6;b++){
                int id=4*(period&low(LOG[b]));
                for(int i=0;i<4;i++)mem[b][id+i].utility &=~(1<<((period>>LOG[b])&1));
            }
        }
    }
    int& sel(const Record&r,int t){assert(t>=0&&t<=5);return selector[(r.fingerprint%64)*4+t/2];}
    Flight read(const Record&r,int rnd){
        Flight p;
        p.coin=rnd;
        p.base=bim[r.base]>1;
        p.second=p.base;
        for(int b=0;b<6;b++){
            const auto&c=mem[b][r.row[b]];
            if(c.tag==r.tag[b]){
                if(p.provider>=0)p.second=p.ctr>=4,p.tag_alt=true;
                p.ctr=c.state;p.utility=c.utility;p.provider=b;p.options=0;
            }else if(c.utility==0)p.options|=1<<b;
        }
        p.forecast=p.second;
        if(p.provider>=0){
            bool direct=p.ctr>=4;
            bool strong=p.ctr<3||p.ctr>4;
            p.selector=!strong&&direct!=p.second;
            if(strong||(p.selector&&sel(r,p.provider)<0))p.forecast=direct;
        }
        return p;
    }
    static int first(int mask,int rnd){
        if(mask==0)return -1;
        unsigned subset=mask&rnd;
        return countr_zero(subset?subset:unsigned(mask));
    }
    int decide(const vector<Record>&v,int i,const Flight&p,bool measure){
        const auto&r=v[i];int m=p.options;
        int raw=first(m,p.coin);
        if(p.provider>=0&&(p.ctr>=4)==r.taken)return -2;
        if(policy==BASE)return raw;
        if(policy==SHALLOW)return first(m,63);
        // Independent fixed bias. Skip the shortest option for half the requests.
        if(policy==DEEP){
            if(mix(23+r.n)&1){int d=m&(m-1);if(d)m=d;}
            return first(m,p.coin);
        }
        int can=m,fit=0,threshold=0;
        for(int k=i-1;k>=max(i-32,0);--k){
            const auto&x=v[k];
            if((policy==REP||policy==COMPARE8)&&i-k>8)break;
            if(policy==COMPARE16&&i-k>16)break;
            if(policy==EXACT){if(x.pc!=r.pc)continue;}
            else if(policy!=ASAME&&policy!=AEITHER&&policy!=ANON&&policy!=NOPC_OVERLAP&&policy!=REP&&((x.fingerprint^r.fingerprint)&(policy==PC4?15:1023)))continue;
            if(measure&&policy==ALL&&r.pc!=x.pc)s.alias++;
            bool same=x.taken==r.taken;
            if(policy==SAME||policy==ASAME)same=!same;
            if(policy==EITHER||policy==AEITHER)same=false;
            U disagreement=(policy==PATH?0:(x.gh^r.gh))|(policy==DIR?0:(x.path^r.path));
            if(policy==REP){if(!same&&!disagreement)return -2;continue;}
            if(same&&policy!=BOTH)continue;
            if(policy==RECENT_OPP)return -2;
            for(int j=0;j<6;j++)if((disagreement&low(2<<j))==0){
                if((policy==OVERLAP||policy==NOPC_OVERLAP)&&(2<<j)<i-k)continue;
                if(policy==DISJOINT&&(2<<j)>=i-k)continue;
                if(same)fit|=1<<j;else can&=~(1<<j),threshold|=1<<j;
            }
            if(!same&&policy==LAST){break;}
        }
        if(policy==DELAY1||policy==DELAY16||policy==PCDELAY)can=m&~delayed(r,p,threshold);
        if(!can)return policy==PICK?raw:-2;
        if(policy==SKIP)return raw;
        if(policy==BOTH&&(can&fit))can&=fit;
        return first(can,p.coin);
    }
    void train(const vector<Record>&v,int i,const Flight&p,bool measure){
        const auto&r=v[i];bool miss=p.forecast!=r.taken;
        if(p.selector){
            int &it=sel(r,p.provider);
            it=clamp(it+(p.second==r.taken?1:-1),-8,7);
        }
        bim[r.base]=sat(bim[r.base],r.taken,3);
        if(p.provider>=0){
            int b=p.provider;auto &c=mem[b][r.row[b]];
            bool stale=c.tag!=r.tag[b];
            if(measure&&stale)s.stale++;
            if(!stale||!(variant&1)){
                bool test=p.forecast!=((variant&2)?p.second:p.base);
                if(variant&8)test&=p.tag_alt;
                int prior=(variant&1)?c.utility:p.utility;
                int gain=test?(miss?-1:1):0;
                if((variant&4)&&p.selector){
                    // Reward the provider when it would have given the right answer
                    // and the alternate would not, even if the selector chose the latter.
                    gain=((p.ctr>=4)==r.taken)?1:-1;
                }
                c={int(r.tag[b]),sat(stale?p.ctr:c.state,r.taken,7),clamp(prior+gain,0,3)};
            }
        }
        if(!miss)return;
        if(p.options){
            int b=decide(v,i,p,measure);
            if(measure){
                s.possible++;s.denied+=b<0;s.numalloc+=b>=0;
                if(b>=0){s.switched+=b!=first(p.options,p.coin);s.dist[b]++;}
            }
            if(b>=0){
                auto &c=mem[b][r.row[b]];
                c={int(r.tag[b]),r.taken?4:3,0};
            }
        }else if(p.provider>=0){
            for(int b=p.provider+1;b<6;b++)mem[b][r.row[b]].utility=0;
        }
    }
    void sim(const vector<Record>&v,int seed,unsigned cut,vector<B>&ref){
        vector<Flight> q(v.size());size_t head=0;
        auto consume=[&](){train(v,int(head),q[head],v[head].n>cut);++head;};
        for(size_t i=0;i<v.size();i++){
            auto &r=v[i];
            while(head<i&&v[head].ready<=r.fetch)consume();
            time(r.fetch);Flight p=read(r,mix(mix(413+seed)^r.n)&63);
            if(policy==BASE)ref[i]=p.forecast;
            if(r.n>cut){
                s.total++;s.errors+=p.forecast!=r.taken;s.disagree+=p.forecast!=ref[i];s.selected+=p.selector;
            }
            q[i]=p;
        }
        while(head<v.size())consume();
    }
};
int main(int argc,char**argv){
    const bool control=getenv("MORE_CONTROLS")!=nullptr;
    assert(argc==6);string mode=argv[2];Stream d(argv[1],mode);
    vector<B> ref(d.input.size());
    for(int seed:{0,11,31,39,53}){
        if((mode!="pip"||control)&&seed>11)continue;
        for(int v:{0,1,2,3,7,10}){
            if(control){if(v!=7&&v!=10)continue;}
            else if(v==10||(mode!="pip"&&v!=0&&v!=7))continue;
            int base=-1;
            for(int pol=0;pol<int(N);pol++){
                if(control){
                    if(pol>=SKIP&&pol< SAME&&pol!=LAST&&pol!=ANON&&pol!=OVERLAP&&pol!=DISJOINT&&pol!=NOPC_OVERLAP)continue;
                    if(v==10&&pol!=BASE&&pol!=ALL&&pol!=ANON&&pol!=DELAY16&&pol!=PCDELAY)continue;
                }else{
                    if(pol>=SAME||(v!=7&&pol>ALL))continue;
                    if(mode!="pip"&&pol>ALL&&seed!=0)continue;
                }
                CPU a(v,Policy(pol));a.sim(d.input,seed,stoul(argv[4]),ref);
                auto&s=a.s;if(!pol)base=s.errors;
                cout<<argv[5]<<','<<argv[3]<<','<<v<<','<<seed<<','<<names[pol]<<','<<s.total<<','<<base<<','<<s.errors<<','<<s.disagree<<','<<s.possible<<','<<s.numalloc<<','<<s.denied<<','<<s.switched<<','<<s.stale<<','<<s.selected<<','<<s.alias;
                for(auto v:s.dist)cout<<','<<v;cout<<'\n';
            }
        }
    }
}
