// Single-threaded AArch64 intersection controls on public anonymous edge lists.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>
#include <string>
#include <zlib.h>
#include <arm_neon.h>
using U=uint32_t;
using L=uint64_t;
using Clock=std::chrono::steady_clock;
using P=const U*;
#define ALWAYS inline __attribute__((always_inline))
struct Graph{
    std::vector<U> edges,start,work,stamps;
    L undirected=0,visits=0,touches=0,left=0,right=0,both=0,nonempty=0,shorts=0;
    U epoch=0;
    Graph(const char* path,U sample,int orientation){
        gzFile file=gzopen(path,"rb");assert(file);
        std::vector<L> pairs;pairs.reserve(std::string(path).find("pokec")!=std::string::npos?31000000:2500000);
        gzbuffer(file,1<<18);
        char buf[128];U maximum=0;
        while(gzgets(file,buf,sizeof(buf))){
            if(buf[0]=='#'||buf[0]=='\n')continue;
            char* nxt;
            U a=std::strtoul(buf,&nxt,10),b=std::strtoul(nxt,&nxt,10);assert(a<20000000&&b<20000000);
            if(a==b)continue;
            if(a>b)std::swap(a,b);
            maximum=std::max(maximum,b);
            pairs.push_back((L(a)<<32)|b);
        }
        assert(gzeof(file));gzclose(file);
        auto unique=[&](){std::sort(pairs.begin(),pairs.end());pairs.erase(std::unique(pairs.begin(),pairs.end()),pairs.end());};
        unique();undirected=pairs.size();
        std::vector<U> degree(maximum+1);
        for(auto x:pairs){degree[x>>32]++;degree[U(x)]++;}
        U ranks=0;
        // Preserve label order while making the indices dense.
        std::vector<U> ordered;ordered.reserve(std::count_if(degree.begin(),degree.end(),[](U k){return k!=0;}));
        for(U v=0;v<=maximum;v++)if(degree[v])ordered.push_back(v);
        auto less=[&](U a,U b){return degree[a]<degree[b]||(degree[a]==degree[b]&&a<b);};
        if(orientation==2)std::sort(ordered.begin(),ordered.end(),less);
        std::vector<U> id(maximum+1);
        for(auto v:ordered)id[v]=ranks++;
        for(auto&x:pairs){
            U a=x>>32,b=x;
            if(orientation&&less(b,a))std::swap(a,b);
            x=(L(id[a])<<32)|id[b];
        }
        if(orientation)std::sort(pairs.begin(),pairs.end());
        start.resize(ranks+1);edges.resize(pairs.size());stamps.resize(ranks);
        U j=0;for(auto x:pairs){start[(x>>32)+1]++;edges[j++]=U(x);}
        for(U u=0;u<ranks;u++){
            start[u+1]+=start[u];
            if(start[u+1]==start[u]||((L(u)*0x9e3779b97f4a7c15ULL)>>32)%sample)continue;
            work.push_back(u);
        }
        assert(start.back()==pairs.size());
        for(U u:work){
            U x=start[u],y=start[u+1];visits+=y-x;
            for(U k=x;k<y;k++){
                U v=edges[k],s=start[v],t=start[v+1];
                if(s==t)continue;
                nonempty++;shorts+=std::min(y-x,t-s)<4;
                touches+=y-x+t-s;
                for(U a=x,b=s;a<y&&b<t;){
                    U va=edges[a],vb=edges[b];
                    left+=va<vb;right+=vb<va;both+=va==vb;
                    a+=va<=vb;b+=vb<=va;
                }
            }
        }
    }
};
enum Method{SCALAR,CARRY,DUAL,MATRIX,HYBRID,GALLOP,STAMP,N};
const char* labels[]={"three","carry","dual","neon4","hybrid","gallop","stamp"};
ALWAYS U scalar(P a,P ae,P b,P be){
    U count=0;
    while(a!=ae&&b!=be){
        U x=*a,y=*b;
        if(x<y)++a;
        else if(y<x)++b;
        else{++count;++a;++b;}
    }
    return count;
}
ALWAYS U carry(P a,P ae,P b,P be){
    U count=0;
    while(a<ae&&b<be){
        U x=*a,y=*b;
        while(x<y)if(++a==ae)return count;else x=*a;
        while(y<x)if(++b==be)return count;else y=*b;
        if(x==y){++count;++a;++b;}
    }
    return count;
}
ALWAYS U dual(P a,P ae,P b,P be){
    U count=0;
    while((a<ae)&(b<be)){
        U x=*a,y=*b;count+=x==y;
        a+=x<=y;b+=y<=x;
    }
    return count;
}
// Compare all 4x4 pairs, advance by the smaller maximum, consume both on equal maxima.
ALWAYS U matrix(P a,P ae,P b,P be){
    uint32x4_t tally=vdupq_n_u32(0);
    while((ae-a>=4)&(be-b>=4)){
        auto x=vld1q_u32(a),y=vld1q_u32(b);
        auto k1=vorrq_u32(vceqq_u32(x,y),vceqq_u32(x,vextq_u32(y,y,1)));
        auto k2=vorrq_u32(vceqq_u32(x,vextq_u32(y,y,2)),vceqq_u32(x,vextq_u32(y,y,3)));
        tally=vsubq_u32(tally,vorrq_u32(k1,k2));
        U ax=a[3],by=b[3];
        a+=4*(ax<=by);b+=4*(by<=ax);
    }
    return vaddvq_u32(tally)+dual(a,ae,b,be);
}
ALWAYS U gallop(P a,P ae,P b,P be){
    if(ae-a>be-b){std::swap(a,b);std::swap(ae,be);}
    U count=0;
    for(;a<ae&&b<be;++a){
        U x=*a;
        if(*b<x){
            U stride=1;
            while(stride<be-b&&b[stride]<x)stride*=2;
            b=std::lower_bound(b+(stride>>1)+1,b+std::min<U>(stride+1,be-b),x);
            if(b==be)break;
        }
        if(*b==x){count++;b++;}
    }
    return count;
}
struct Result{
    L total=0,hash=0;
    bool operator==(const Result&)const=default;
};
template<Method M>
__attribute__((noinline)) Result test(Graph&g){
    Result result;
    P data=g.edges.data(),index=g.start.data();
    auto stamps=g.stamps.data();
    for(U u:g.work){
        U x=index[u],y=index[u+1];
        if constexpr(M==STAMP){
            if(!++g.epoch){std::fill(g.stamps.begin(),g.stamps.end(),0);++g.epoch;}
            for(U k=x;k<y;k++)stamps[data[k]]=g.epoch;
        }
        for(U k=x;k<y;k++){
            U v=data[k],s=index[v],t=index[v+1];
            if(s==t)continue;
            P a=data+x,ae=data+y,b=data+s,be=data+t;
            U z=0;
            if constexpr(M==SCALAR)z=scalar(a,ae,b,be);
            if constexpr(M==CARRY)z=carry(a,ae,b,be);
            if constexpr(M==DUAL)z=dual(a,ae,b,be);
            if constexpr(M==MATRIX)z=matrix(a,ae,b,be);
            if constexpr(M==HYBRID){
                U lo=std::min(y-x,t-s),hi=std::max(y-x,t-s);
                if(a[0]<=be[-1]&&b[0]<=ae[-1])z=hi>=lo*32?gallop(a,ae,b,be):matrix(a,ae,b,be);
            }
            if constexpr(M==GALLOP)z=gallop(a,ae,b,be);
            if constexpr(M==STAMP)for(;b<be;++b)z+=stamps[*b]==g.epoch;
            result.total+=z;result.hash+=L(k)*z;
        }
    }
    return result;
}
int main(int argc,char**argv){
    assert(argc==6);U sample=atoi(argv[3]),orientation=atoi(argv[4]),reps=atoi(argv[5]);
    Graph g(argv[1],sample,orientation);
    using Kernel=Result(*)(Graph&);
    Kernel methods[]={test<SCALAR>,test<CARRY>,test<DUAL>,test<MATRIX>,test<HYBRID>,test<GALLOP>,test<STAMP>};
    auto expect=methods[0](g);assert(expect.total==g.both);
    std::mt19937 rng(171);std::array<U,N> order;
    for(U i=0;i<N;i++){order[i]=i;assert(methods[i](g)==expect);}
    std::cout<<"graph,sample,orientation,round,method,nodes,edges,sources,visits,nonempty,short,touches,left,right,triangles,hash,iters,ns\n";
    for(U r=1;r<=reps;r++){
        std::shuffle(order.begin(),order.end(),rng);
        for(auto m:order){
            auto start=Clock::now();L elapsed=0,iterations=0;
            do{
                auto z=methods[m](g);assert(z==expect);
                elapsed=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-start).count();iterations++;
            }while(elapsed<12000000);
            std::cout<<argv[2]<<","<<sample<<","<<orientation<<","<<r<<","<<labels[m]<<","<<g.start.size()-1<<","<<g.undirected<<","<<g.work.size()<<","<<g.visits<<","<<g.nonempty<<","<<g.shorts<<","<<g.touches<<","<<g.left<<","<<g.right<<","<<expect.total<<","<<expect.hash<<","<<iterations<<","<<elapsed<<"\n";
        }
        std::cout.flush();
    }
    return 0;
}
