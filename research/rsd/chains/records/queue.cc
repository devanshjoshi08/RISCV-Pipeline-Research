#include "../frontier/timing.hpp"
#include <tuple>
#include <queue>
struct Branch{I fetch,ready;bool measured,error;};
struct Wait {
    I ready,id;
    bool operator<(const Wait &b)const{return std::tie(ready,id)>std::tie(b.ready,b.id);}
};
using Queue=std::priority_queue<Wait>;
int main(int argc,char **argv){
    assert(argc==2);
    bool retire=argv[1][0]=='r';
    Event e;
    std::vector<Branch> b;
    I arch=0,high=0,end=0;
    while(fread(&e,sizeof e,1,stdin)){
        arch+=e.end();
        high=std::max(high,e.ex());end=e.fetch();
        if(e.kind()!=3)continue;
        assert(e.end()&&e.ex()>e.fetch());
        b.push_back({e.fetch(),retire?high:e.ex(),arch>400000,e.cost!=0});
    }
    assert(feof(stdin)&&arch==2400000);
    // Unlimited observer. Callbacks at the current cycle precede arrivals.
    Queue live;
    I peak=0;
    for(I j=0;j<b.size();j++){
        auto a=b[j];
        while(!live.empty()&&live.top().ready<=a.fetch)live.pop();
        live.push({a.ready,j});peak=std::max(peak,I(live.size()));
    }
    while(!live.empty()&&live.top().ready<=end)live.pop();
    printf("%zu %zu %u\n",b.size(),live.size(),peak);
    for(I kib:{1u,2u})for(I width:{0u,2u})for(I addr:{141u,128u,91u}){
        if(!retire&&addr==91)continue;
        I cap=(kib*8192-(addr==91?45:0))/(addr+24);
        I denied=0,miss=0,requests=0,errors=0,used=0,last=0,delayed=0;
        Queue wait;
        for(I j=0;j<b.size();j++){
            auto a=b[j];
            while(!wait.empty()){
                auto next=wait.top();
                I tick=std::max(next.ready,last+I(width&&used==width));
                if(tick>a.fetch)break;
                if(tick!=last)used=0;
                last=tick;used++;
                delayed+=b[next.id].measured&&tick>next.ready;
                wait.pop();
            }
            if(a.measured){requests++;errors+=a.error;}
            if(wait.size()==cap){
                if(a.measured){denied++;miss+=a.error;}
            }else wait.push({a.ready,j});
        }
        printf("%u %u %u %u %u %u %u %u %u\n",kib,width,addr,cap,requests,errors,denied,miss,delayed);
    }
}
