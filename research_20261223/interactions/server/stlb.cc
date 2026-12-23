// Translation interference headroom. No ASIDs or page mappings are available in LLBP traces.
#include "../champ.hh"
#include <zlib.h>
#include <unordered_set>
#include <bit>
using namespace std;
U scramble(U x){x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
struct Page {U tag;int set;};
struct Ref {
    U key,signature;
    int set,n,next=INT_MAX;
    bool code,kernel,cold,first,icold,jump;
};
struct Layout {
    const char*name;int iuser,ikernel,duser,dkernel;
    bool xor_index=false,lowonly=false;
    int stsets=128;
    Page map(U va,bool code)const{
        bool high=va>>63;
        int shift=code?(high?ikernel:iuser):(high?dkernel:duser);
        U p=va>>shift;
        U key=(p<<1)|(shift==21);
        int index=int((xor_index?(p^(p>>7)^(p>>14)):p)&(stsets-1));
        return {key,index};
    }
};
template<int N>struct Way{
    U tag=~0ULL;bool code=false;
    int frequency=0,next=INT_MAX;
};
enum Rule {LRU,ITP,PROTECT,ISOLATED,MINIMUM,PRIORITY,D0,D4,D8,D10,EMPTY,CAP2,CAP4,CAP8,END};
const char* tags[]={"lru","itp","strict","private","min_private","mandatory","d0","d4","d8","d10","nocode","cap2","cap4","cap8"};
template<int Ways>struct Set {
    Way<Ways> vals[Ways];
    int valid=0;
    bool step(const Ref&r,Rule kind){
        int ncode=0;
        if(kind>=EMPTY){
            for(int l=0;l<valid;l++)ncode+=vals[l].code;
            if(kind==EMPTY)kind=ncode==0&&!r.code?LRU:ITP;
            else{
                int cap=kind==CAP2?2:kind==CAP4?4:8;
                kind=ncode<=cap?PRIORITY:LRU;
            }
        }
        int j=0;
        for(;j<valid&&vals[j].tag!=r.key;++j){}
        bool hit=j<valid;
        auto x=hit?vals[j]:Way<Ways>{r.key,r.code,0,r.next};
        if(kind==MINIMUM){
            if(!hit&&j==Ways){
                int pick=0;
                for(int i=1;i<Ways;i++)if(vals[i].next>vals[pick].next)pick=i;
                if(vals[pick].next<=r.next)return false;
                j=pick;
            }
            if(j==valid)++valid;
            x.next=r.next;vals[j]=x;return hit;
        }
        if(!hit&&j==Ways){
            j=Ways-1;
            if(kind==PROTECT||kind==PRIORITY){
                while(j>=0&&vals[j].code)--j;
                if(j<0){
                    if(kind==PROTECT&&!r.code)return false;
                    j=Ways-1;
                }
            }
        }
        if(kind==PROTECT||kind==PRIORITY)x.code|=r.code;
        if(j==valid)++valid;
        int pos=0;
        if(kind==ITP||(kind>=D0&&kind<=D10)){
            if(x.code){
                pos=hit&&x.frequency>=7?0:4;
                if(hit)x.frequency=std::min(7,x.frequency+1);
            }else pos=hit?3:kind==D0?0:kind==D4?4:kind==D8?8:kind==D10?10:Ways-1;
            pos=min(valid-1,pos);
        }
        while(j<pos){vals[j]=vals[j+1];j++;}
        while(j>pos){vals[j]=vals[j-1];j--;}
        vals[j]=x;
        return hit;
    }
};
struct Counter {
    U l1=0,walk=0,cold=0,first=0,repeat=0,icold=0,jump=0,basefix=0,baseharm=0,itpfix=0,itpharm=0,fix_icold=0,fix_jump=0,xmiss=0,warmfix=0,warmharm=0;
};
struct State {
    Layout cfg;
    array<Set<4>,16> il1,dl1;
    vector<Ref> events;
    unordered_set<U> seen,seen_i,seen_d;
    array<int,2> inst{},refs{},imiss{},unique{};
    U lastI=~0ULL,lastD=~0ULL,lastLine=~0ULL,digest=0;
    Cache<64,8> icache;
    State(Layout c):cfg(c){events.reserve(50000);}
    void access(U va,int n,bool code,bool kernel,bool warm,bool icold,bool jump){
        auto p=cfg.map(va,code);U &last=code?lastI:lastD;
        if(p.tag==last)return;
        last=p.tag;
        Ref r{p.tag,digest,p.set,n,INT_MAX,code,kernel,false,false,icold,jump};
        if((code?il1:dl1)[p.set%16].step(r,LRU))return;
        r.cold=seen.insert(p.tag).second;
        r.first=(code?seen_i:seen_d).insert(p.tag).second;
        events.push_back(r);
        if(code)unique[kernel]+=r.first;
    }
    void ingest(const Inst&r,int n,bool warm,bool jump){
        bool kernel=r.ip>>63;
        if(kernel&&cfg.lowonly)return;
        bool icold=false;
        if(lastLine!=r.ip>>6){
            lastLine=r.ip>>6;icold=!icache.access(lastLine);
            digest=(digest<<8)^(scramble(r.ip)&255);
        }
        if(!warm){inst[kernel]++;imiss[kernel]+=icold;}
        access(r.ip,n,true,kernel,warm,icold,jump);
        for(U a:r.rd)if(a){refs[kernel]+=!warm;access(a,n,false,kernel,warm,false,false);}
        for(U a:r.wr)if(a){refs[kernel]+=!warm;access(a,n,false,kernel,warm,false,false);}
    }
    void run(const char*name,int total,int warm,ostream*dups){
        unordered_map<U,int> next[2];
        for(int i=int(events.size())-1;i>=0;i--){
            auto&r=events[i];auto &v=next[r.code];
            auto[it,fresh]=v.try_emplace(r.key,i);
            if(!fresh){r.next=it->second;it->second=i;}
        }
        Counter counts[END][2][2];
        int num=std::getenv("INSERT")?int(END):6;
        array<array<Set<12>,128>,END+2> b{};
        for(auto&r:events){
            bool hit[END]{};
            for(int j=0;j<num;j++)hit[j]=b[(j==ISOLATED||j==MINIMUM)&&!r.code?(int(END)+j-ISOLATED):j][r.set].step(r,Rule(j));
            if(r.n<warm)continue;
            if(dups&&r.code&&r.kernel&&!hit[ITP]&&!r.first){
                *dups<<name<<","<<scramble(r.key)<<","<<r.signature<<","<<hit[PROTECT]<<"\n";
            }
            for(int j=0;j<num;j++){
                auto &s=counts[j][r.kernel][r.code];s.l1++;
                if(!hit[j]){
                    s.walk++;s.cold+=r.cold;s.first+=r.first;
                    s.repeat+=!r.first;
                    s.icold+=r.icold&&!r.first;s.jump+=r.jump&&!r.first;
                    s.xmiss+=hit[ISOLATED]&&!r.first;
                }
                s.basefix+=!hit[LRU]&&hit[j];s.baseharm+=hit[LRU]&&!hit[j];
                s.itpfix+=!hit[ITP]&&hit[j];s.itpharm+=hit[ITP]&&!hit[j];
                s.warmfix+=!r.first&&!hit[ITP]&&hit[j];s.warmharm+=!r.first&&hit[ITP]&&!hit[j];
                s.fix_icold+=r.icold&&!hit[ITP]&&hit[j]&&!r.first;
                s.fix_jump+=r.jump&&!hit[ITP]&&hit[j]&&!r.first;
            }
        }
        for(int j=0;j<num;j++)for(int k=0;k<2;k++)for(int code=0;code<2;code++){
            auto&s=counts[j][k][code];
            std::cout<<name<<","<<cfg.name<<","<<total-warm<<","<<warm<<","<<inst[k]<<","<<refs[k]<<","<<imiss[k]<<","<<unique[k]<<","<<tags[j]<<","<<(k?"high":"low")<<","<<(code?"i":"d");
            for(U x:{s.l1,s.walk,s.cold,s.first,s.repeat,s.icold,s.jump,s.basefix,s.baseharm,s.itpfix,s.itpharm,s.fix_icold,s.fix_jump,s.xmiss,s.warmfix,s.warmharm})std::cout<<","<<x;
            std::cout<<"\n";
        }
    }
};
int main(int argc,char**argv){
    if(argc<5)return 1;
    int total=atoi(argv[3]),warm=atoi(argv[4]);assert(total>warm);
    gzFile f=gzopen(argv[1],"rb");assert(f);gzbuffer(f,262144);
    std::vector<Inst> trace(total);
    if(gzread(f,trace.data(),trace.size()*sizeof(Inst))!=trace.size()*sizeof(Inst))throw runtime_error("insufficient prefix");
    gzclose(f);
    std::cout<<"program,layout,roi,warm,inst,refs,icmiss,uniq_i,mode,origin,type,l1,walk,cold,first,repeat,icold,jump,lru_fix,lru_harm,itp_fix,itp_harm,fix_icold,fix_jump,xmiss,warmfix,warmharm\n";
    ofstream dup;if(argc>5)dup.open(argv[5]);
    for(auto cfg:std::array<Layout,7>{{
         {"base",12,12,12,12},{"xor",12,12,12,12,true},{"huge_text",21,21,12,12},
         {"huge_kernel",12,21,12,21},{"huge_data",12,12,21,21},{"huge_all",21,21,21,21},
         {"low",12,12,12,12,false,true}}}){
        if(std::getenv("INSERT")&&cfg.name!=std::string("base")&&cfg.name!=std::string("xor"))continue;
        State z(cfg);U last=0;
        for(int n=0;n<total;n++){
            auto&r=trace[n];assert(r.ip&&r.br<=1&&r.tk<=1);
            bool jump=n&&(r.ip-last>15||trace[n-1].tk);
            z.ingest(r,n,n<warm,jump);
            last=r.ip;
        }
        z.run(argv[2],total,warm,cfg.name==std::string("base")&&dup.is_open()?&dup:nullptr);
    }
}
