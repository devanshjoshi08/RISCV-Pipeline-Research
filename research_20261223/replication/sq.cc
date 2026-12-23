// Conventional exhaustive search as independent correctness reference on v2events.
// First pass materializes backward store list. Second pass sorts queries by ready time.
// No shared code or data structures with the queue implementations, only event format.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cassert>
#include <iostream>
#include <cstdio>
#include <vector>
#include <map>
using namespace std;
using U=uint64_t;
struct E{unsigned id,ready,retire,data,size,wr;U addr,pc;};
static_assert(sizeof(E)==40);
bool overlaps(U b,U e,const E&s){return s.addr<e&&s.addr+s.size>b;}
bool covers(U b,U e,const E&s){return s.addr<=b&&s.addr+s.size>=e;}
struct Result {long no=0,fwd=0,slow=0,mixed=0,single=0,miss=0;
    void print(){cout<<','<<no<<','<<fwd<<','<<slow<<','<<mixed<<','<<single<<','<<miss;}
};
int main(int argc,char**argv){
    assert(argc==4);
    unsigned warm=stoul(argv[2]),tail=stoul(argv[3]);
    vector<E> stores{{}},ops;
    E e;unsigned last=0;
    while(fread(&e,1,sizeof e,stdin)==sizeof e){
        assert(e.ready<=e.retire&&e.size>0);last=max(last,e.id);
        if(e.wr)stores.push_back(e);
        ops.push_back(e);
    }
    assert(feof(stdin)&&ops.size()>1);
    sort(stores.begin(),stores.end(),[](auto a,auto b){return a.id<b.id;});
    for(size_t k=1;k<stores.size();k++)assert(stores[k-1].id<stores[k].id&&stores[k-1].retire<=stores[k].retire);
    sort(ops.begin(),ops.end(),[](auto a,auto b){
        return a.ready!=b.ready?a.ready<b.ready:a.wr!=b.wr?a.wr>b.wr:a.id<b.id;
    });
    array<vector<unsigned>,512> rows{};
    size_t ihead=1;
    long total=0,good=0,probe=0,unresolved=0,split=0,aliases=0;
    Result stats[3];
    for(E e:ops){
        while(ihead<stores.size()&&stores[ihead].retire+tail<e.ready)ihead++;
        const unsigned f=stores[ihead-1].id;
        if(e.wr){
            auto it=lower_bound(stores.begin(),stores.end(),e.id,[](auto x,unsigned y){return x.id<y;});
            for(U l=e.addr/8;l<=(e.addr+e.size-1)/8;l++){
                auto &q=rows[l%512];
                q.insert(lower_bound(q.begin(),q.end(),it-stores.begin(),greater<>()),it-stores.begin());
                if(q.size()>4)q.pop_back();
            }
            continue;
        }
        if(e.id<=warm)continue;
        total++;
        bool slow[3]{},forward[3]{},partial[3]{},overflow[3]{},stale[3]{};
        auto laststore=lower_bound(stores.begin(),stores.end(),e.id,[](auto x,unsigned y){return x.id<y;});
        int nf=0;bool miss=false,alias=false;
        for(U b=e.addr;b<e.addr+e.size;){
            const U en=min(e.addr+e.size,(b/8+1)*8);
            nf++;probe++;
            auto &q=rows[(b/8)%512];
            unsigned expected=0;
            for(auto w=laststore;w!=stores.begin()+ihead;){
                auto &s=*--w;
                assert(s.id>f&&s.id<e.id);
                if(!overlaps(b,en,s))continue;
                if(s.ready>e.ready){miss=true;continue;}
                expected=w-stores.begin();break;
            }
            alias|=bool(expected);
            for(int k=1;k<=3;k++){
                unsigned got=0;
                for(size_t j=0;j<q.size()&&j<unsigned(k);j++){
                    auto &s=stores[q[j]];
                    if(s.id>f&&s.id<e.id&&overlaps(b,en,s)){got=q[j];break;}
                }
                unsigned d=q.size()>size_t(k)?stores[q[k]].id:0;
                bool lost=d>f,part=got&&!covers(b,en,stores[got]);
                bool uncertain=lost&&!got;
                if(!part&&!uncertain){assert(got==expected);good++;}
                if(got){assert(got==expected&&stores[got].id>d);forward[k-1]=true;}
                if(part)partial[k-1]=true;
                if(uncertain)overflow[k-1]=true;
                if(!got&&expected)stale[k-1]=true;
                slow[k-1]|=part||uncertain;
            }
            b=en;
        }
        unresolved+=miss;aliases+=alias;split+=nf>1;
        for(int k=0;k<3;k++){
            auto&r=stats[k];
            if(slow[k]){
                r.slow++;
                r.mixed+=partial[k];r.single+=overflow[k];r.miss+=stale[k];
            }else if(forward[k])r.fwd++;
            else r.no++;
        }
    }
    cout<<argv[1]<<','<<warm<<','<<last<<','<<tail<<','<<total<<','<<probe<<','<<split<<','<<aliases<<','<<unresolved<<','<<good;
    for(auto&r:stats)r.print();
    cout<<'\n';
}
