#include "ai.hh"
#include <climits>
struct Ref {U pc,line;int t,next;bool write;};
template<int Ways>
struct L1 {
    enum Policy {LRU,LRRIP,BRRIP,LIP,BELADY,OPT,SHiP,MRU};
    struct Block{
        U tag=~U(0);
        int used=-1;
        uint16_t sig=0;
        B rrpv=3;
        bool touch=false;
    };
    vector<array<Block,Ways>> set;
    int misses=0,stores=0,ctr=0;
    Policy p;
    int shct[16384]{};
    explicit L1(int kb,Policy pol):set(kb*16/Ways),p(pol){}
    void at(const Ref &a,int i,bool active){
        auto&v=set[a.line%set.size()];
        uint16_t sig=((a.pc>>7)^a.pc)&0x3fff;
        Block*dst=nullptr;
        for(auto&b:v){
            if(b.tag==a.line){
                b.used=(p==BELADY||p==OPT)?a.next:i;
                b.rrpv=0;
                if(p==SHiP&&shct[b.sig]<7)++shct[b.sig];
                b.touch=true;
                return;
            }
            if(b.tag==~U(0))dst=&b;
        }
        if(active){misses+=!a.write;stores+=a.write;}
        if(!dst){
            dst=&v[0];
            for(auto&b:v){
                if((p==OPT||p==BELADY||p==MRU)? b.used>dst->used :
                   (p==LRU||p==LIP)? b.used<dst->used:b.rrpv>dst->rrpv) dst=&b;
            }
            if(p==OPT&&a.next>=dst->used)return;
            if(p==LRRIP||p==BRRIP||p==SHiP){
                int diff=3-dst->rrpv;
                for(auto&b:v)b.rrpv+=diff;
            }
            if(p==SHiP&&!dst->touch&&shct[dst->sig])--shct[dst->sig];
        }
        B rrpv=p==BRRIP?(++ctr%32?3:2):p==SHiP?(shct[sig]?2:3):2;
        *dst={a.line,p==BELADY||p==OPT?a.next:p==LIP?-i:i,sig,rrpv,false};
    }
};
int main(int argc,char**argv){
    assert(argc>=6);
    int n=atoi(argv[3]),warm=atoi(argv[4]),width=atoi(argv[5]);
    int sectors=argc>6?atoi(argv[6]):64, merge=argc>7?atoi(argv[7]):0;
    assert((sectors==32||sectors==64||sectors==128)&&merge>=0);
    unordered_map<U,int>last;
    Stream f(argv[1]);Rec r;
    vector<Ref> refs;refs.reserve(n);
    for(int i=1;i<=n;++i){
        if(!f.read(r))throw runtime_error("short");
        auto emit=[&](U a,bool wr){
            if(!a)return;
            for(U line=a/sectors;line<=(a+width-1)/sectors;++line){
                if(merge&&!wr&&last[line]>0&&i-last[line]<=merge)continue;
                last[line]=wr?0:i;
                refs.push_back({r.pc,line,i,INT_MAX,wr});
            }
        };
        for(U a:r.rd)emit(a,false);
        for(U a:r.wr)emit(a,true);
    }
    unordered_map<U,int> latest;
    for(int i=int(refs.size());i-->0;){
        auto&r=refs[i];auto&slot=latest[r.line];
        if(slot)r.next=slot;
        slot=i;
    }
    using Cache=L1<8>;
    for(int kb:{16,32,64,128}){
        if(argc>6) cout<<sectors<<','<<merge<<','<<count_if(refs.begin(),refs.end(),[&](const Ref&r){return r.t>warm;})<<',';
        cout<<argv[2]<<','<<n-warm<<','<<width<<','<<kb;
        for(int pol=0;pol<8;++pol){
            Cache c(kb*64/sectors,Cache::Policy(pol));
            for(int i=0;i<int(refs.size());i++)c.at(refs[i],i,refs[i].t>warm);
            cout<<','<<c.misses<<','<<c.stores;
        }
        cout<<'\n';
    }
}
