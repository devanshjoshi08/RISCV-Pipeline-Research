// Independent DPC4 inference check. Sort all references by line, then by time.
// C++20 little-endian hosts. Read exactly 1.5M 64-byte records per file.
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <string>
#include <map>
#include <vector>
#include <unordered_map>
#include <zlib.h>
using namespace std;
using U=uint64_t;
U get64(const unsigned char* p){U x; memcpy(&x,p,8);return x;}
struct Ref{U ea,pc;int n;bool wr,miss;};
using Set=array<U,8>;
struct Lru{
    Set a[64]{};
    bool miss(U addr){
        U line=addr/64;
        auto&z=a[line%64];U key=line+1;
        auto it=find(z.begin(),z.end(),key);
        bool m=it==z.end();
        if(m)--it;
        move_backward(z.begin(),it,it+1);
        z.front()=key;return m;
    }
};
int main(int argc,char**argv){
    assert(argc==3);
    gzFile gz=gzopen(argv[1],"rb");assert(gz);gzbuffer(gz,1<<20);
    constexpr int cut=100000,end=1500000;
    vector<Ref> refs;
    Lru l;
    int upper=0,pcupper=0,count=0,stores=0,miss=0,smiss=0,unaligned=0,dups=0;
    U minaddr=~0ull,maxaddr=0;
    alignas(8) unsigned char buf[64*1000];
    for(int first=1;first<=end;first+=1000){
        assert(gzread(gz,buf,sizeof buf)==sizeof buf);
        for(int n=first;n<first+1000;++n){
            auto*p=buf+64*(n-first);
            auto pc=get64(p);
            if(pc>>32)pcupper++;
            assert(p[8]<=1&&p[9]<=1);
            U prior=0;
            for(int off:{32,40,48,56,16,24}){
                U ea=get64(p+off);if(!ea)continue;
                minaddr=min(minaddr,ea);maxaddr=max(maxaddr,ea);
                upper+=ea>0xffffffffull;
                bool wr=off<32;bool m=l.miss(ea);
                refs.push_back({ea,pc,n,wr,m});
                if(n>cut){
                    dups+=ea==prior;prior=ea;
                    if(wr){stores++;smiss+=m;}
                    else{count++;miss+=m;unaligned+=(ea%32!=0);}
                }
            }
        }
    }
    gzclose(gz);
    stable_sort(refs.begin(),refs.end(),[](auto a,auto b){return a.ea/64<b.ea/64;});
    struct Pair{int n=0,m=0;U pc=0,prior_pc=0;};
    Pair seen[64]{};int writes=0,prev=0,recur=0,periodic=0,clean3=0,aliased=0,alt=0,mperiodic=0,mcold=0,msame=0,rep=0,repm=0,samebank=0;
    U line=~0ull,lea=0,lpc=0;
    map<int,int> dist;
    map<pair<U,int>,int>pcdist;
    for(auto r:refs){
        if(line!=r.ea/64){
            fill(begin(seen),std::end(seen),Pair{});line=r.ea/64;
            writes=0;prev=0;lpc=lea=0;
        }
        if(r.wr){writes=r.n;prev=r.n;lea=r.ea;lpc=r.pc;continue;}
        Pair &z=seen[r.ea%64];
        if(r.n>cut){
            int d=r.n-z.n;
            mcold+=r.miss&&!prev;
            msame+=r.miss&&lpc==r.pc;
            samebank+=lpc==r.pc;
            alt+=prev&&r.ea!=lea&&(r.ea^lea)==32;
            if(z.n>writes){
                rep++;repm+=r.miss;
                if(d>128){
                    recur++;
                    if(r.pc==z.pc&&d==z.n-z.m){
                        periodic++;mperiodic+=r.miss;
                        clean3+=z.m>writes&&z.prior_pc==r.pc;
                        aliased+=lpc!=r.pc;
                        dist[d]++;pcdist[{r.pc,d}]++;
                    }
                }
            }
        }
        z={r.n,z.n,r.pc,z.pc};
        prev=r.n;lea=r.ea;lpc=r.pc;
    }
    vector<pair<int,int>> v;
    for(auto [d,c]:dist)v.push_back({c,d});
    sort(v.rbegin(),v.rend());v.resize(4);
    map<U,int> mx;
    for(auto [pd,c]:pcdist)mx[pd.first]=max(mx[pd.first],c);
    int modal=0;for(auto [_,c]:mx)modal+=c;
    printf("%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%llu,%llu,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d",argv[2],count,stores,upper,pcupper,miss,smiss,mcold,unaligned,dups,(unsigned long long)minaddr,(unsigned long long)maxaddr,rep,repm,recur,periodic,clean3,mperiodic,aliased,modal,samebank,msame,alt,v[0].second,v[0].first,v[1].second);
    printf(",%d\n",v[1].first);
}
