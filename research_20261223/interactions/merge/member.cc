// Temporary membership on the same graph samples and orientations as native.cc.
#define main merge_reference_main
#include "native.cc"
#undef main
#include <ctime>
namespace member{
enum Variant{FULL,SMALL,BYTE,BIT,BYTEGEN,DIRECT,PAIR,FILTER,LOWER,COUNT};
const char* names[]={"stamp32","stamp16","byte","bit","stamp8","direct","two","filter","scan"};
struct Scratch{
    std::vector<uint16_t> half;
    std::vector<uint8_t> byte;
    std::vector<L> bits;
    std::array<U,2048> in{},spill{};
    std::array<L,128> maybe{};
    U gen=0;
    Scratch(U n):half(n),byte(n),bits((n+63)/64){}
};
struct Time{
    Result value;
    L probes=0,spill=0,source_spill=0;
};
template<Variant V>
__attribute__((noinline)) Time kernel(Graph&g,Scratch&t){
    Result result;
    P data=g.edges.data(),index=g.start.data();
    U* full=g.stamps.data();auto half=t.half.data();auto byte=t.byte.data();auto bits=t.bits.data();
    U* in=t.in.data();U* extra=t.spill.data();L* filter=t.maybe.data();
    L probes=0,bad=0,sources=0;
    for(U u:g.work){
        U x=index[u],y=index[u+1],gen=++t.gen;
        bool over=false;
        if constexpr(V==FULL||V==FILTER){
            if(!gen){std::fill(g.stamps.begin(),g.stamps.end(),0);gen=++t.gen;}
        }
        if constexpr(V==FILTER)t.maybe.fill(0);
        if constexpr(V==BYTEGEN){gen&=255;if(!gen){std::fill(t.byte.begin(),t.byte.end(),0);gen=++t.gen&255;}}
        if constexpr(V==SMALL){gen&=65535;if(!gen){std::fill(t.half.begin(),t.half.end(),0);gen=++t.gen&65535;}}
        if constexpr(V==DIRECT||V==PAIR){
            gen<<=21;
            if(!gen){t.in.fill(0);if constexpr(V==PAIR)t.spill.fill(0);gen=(++t.gen)<<21;}
        }
        if constexpr(V!=LOWER){
          for(U k=x;k<y;k++){
            U z=data[k];
            if constexpr(V==FULL||V==FILTER)full[z]=gen;
            if constexpr(V==SMALL)half[z]=gen;
            if constexpr(V==BYTE)byte[z]=1;
            if constexpr(V==BYTEGEN)byte[z]=gen;
            if constexpr(V==BIT)bits[z>>6]|=L(1)<<(z&63);
            if constexpr(V==FILTER)filter[(z>>6)&127]|=L(1)<<(z&63);
            if constexpr(V==DIRECT||V==PAIR){
                U idx=(z^(z>>11))&2047;
                if((in[idx]&0xffe00000u)!=gen)in[idx]=gen|z;
                else if(V==PAIR&&(extra[idx]&0xffe00000u)!=gen)extra[idx]=gen|z;
                else{over=true;break;}
            }
          }
          if constexpr(V==DIRECT||V==PAIR)if(over){
              sources++;
              for(U k=x;k<y;k++){U z=data[k];bits[z>>6]|=L(1)<<(z&63);}
          }
        }
        for(U k=x;k<y;k++){
            U v=data[k],s=index[v],end=index[v+1];
            if(s==end)continue;
            probes+=end-s;
            P b=data+s,be=data+end;U z=0;
            if constexpr(V==FULL)for(;b<be;++b)z+=full[*b]==gen;
            if constexpr(V==SMALL)for(;b<be;++b)z+=half[*b]==gen;
            if constexpr(V==BYTE)for(;b<be;++b)z+=byte[*b];
            if constexpr(V==BYTEGEN)for(;b<be;++b)z+=byte[*b]==gen;
            if constexpr(V==LOWER)for(;b<be;++b)z+=*b==gen;
            if constexpr(V==BIT)for(;b<be;++b)z+=(bits[*b>>6]>>(*b&63))&1;
            if constexpr(V==FILTER)for(;b<be;++b)if((filter[(*b>>6)&127]>>(*b&63))&1){z+=full[*b]==gen;bad++;}
            if constexpr(V==DIRECT||V==PAIR){
                if(over){
                    bad+=end-s;
                    for(;b<be;++b)z+=(bits[*b>>6]>>(*b&63))&1;
                }else for(;b<be;++b){
                    U i=(*b^(*b>>11))&2047;
                    bool h=(in[i]==(gen|*b));
                    if constexpr(V==PAIR)h|=extra[i]==(gen|*b);
                    z+=h;
                }
            }
            result.total+=z;result.hash+=L(k)*z;
        }
        if constexpr(V==BYTE)for(U k=x;k<y;k++)byte[data[k]]=0;
        if constexpr(V==BIT||V==DIRECT||V==PAIR)if(V==BIT||over)for(U k=x;k<y;k++)bits[data[k]>>6]=0;
    }
    return {result,probes,bad,sources};
}
void bench(Graph&g,const char*name,U sample,U orientation,U reps){
    assert(g.start.size()-1<1u<<21);
    using F=Time(*)(Graph&,Scratch&);
    F methods[]={kernel<FULL>,kernel<SMALL>,kernel<BYTE>,kernel<BIT>,kernel<BYTEGEN>,kernel<DIRECT>,kernel<PAIR>,kernel<FILTER>,kernel<LOWER>};
    std::vector<Scratch> scratch;
    std::mt19937 rng(471);std::array<U,COUNT> order;
    Result ref=test<STAMP>(g);
    assert(ref.total==g.both);
    for(U m=0;m<COUNT;m++){
        order[m]=m;
        scratch.emplace_back(g.start.size());
        if(m==FULL||m==FILTER)std::fill(g.stamps.begin(),g.stamps.end(),0);
        auto ans=methods[m](g,scratch.back());assert(m==LOWER||ans.value==ref);
    }
    // Each stamp implementation has a private table for persistent generations.
    std::vector<U> full(g.stamps.size()),filtered(g.stamps.size());
    std::cout<<"graph,sample,orientation,round,variant,nodes,edges,sources,queries,probes,triangles,hash,slow,spills,iters,wall_ns,cpu_ns\n";
    for(U r=1;r<=reps;r++){
        std::shuffle(order.begin(),order.end(),rng);
        for(auto m:order){
            if(m==FULL)g.stamps.swap(full);
            if(m==FILTER)g.stamps.swap(filtered);
            auto start=Clock::now();auto cpu=std::clock();L elapsed=0,iterations=0;
            Time z{};
            do{
                z=methods[m](g,scratch[m]);assert(m==LOWER||z.value==ref);
                elapsed=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-start).count();iterations++;
            }while(elapsed<15000000);
            L user=L(std::clock()-cpu)*1000000000/CLOCKS_PER_SEC;
            if(m==FULL)g.stamps.swap(full);
            if(m==FILTER)g.stamps.swap(filtered);
            std::cout<<name<<","<<sample<<","<<orientation<<","<<r<<","<<names[m]<<","<<g.start.size()-1<<","<<g.edges.size()<<","<<g.work.size()<<","<<g.nonempty<<","<<z.probes<<","<<z.value.total<<","<<z.value.hash<<","<<z.spill<<","<<z.source_spill<<","<<iterations<<","<<elapsed<<","<<user<<"\n";
        }
        std::cout.flush();
    }
}
}
int main(int argc,char**argv){
    assert(argc==6);
    U sample=atoi(argv[3]),orientation=atoi(argv[4]),reps=atoi(argv[5]);
    Graph g(argv[1],sample,orientation);member::bench(g,argv[2],sample,orientation,reps);
}
