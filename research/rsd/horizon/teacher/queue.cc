// Service slots reserved on arrival implement a FIFO with one write per tick.
#include <vector>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <tuple>
using U=uint64_t;
struct Raw{U id,pc,tick,ex,slow,y;};
struct Op{U t,i; int kind;};
struct Array{
    int state[2048]{},dis=0,err=0,updates=0;
    void read(U key,const Raw& a){dis+=((state[key]>0)!=a.slow);err+=((state[key]>0)!=a.y);}
    void apply(U key,const Raw& a,bool repair,bool weak,bool scored){
        int &z=state[key];
        if(repair&&weak&&!(z==0||z==1))return;
        if(repair&&scored)updates++;
        z=std::clamp(z+((repair?a.y:a.slow)?1:-1),-1,2);
    }
};
int main(int argc,char **argv){
    assert(argc==2);
    U warm=strtoull(argv[1],nullptr,10);
    std::vector<Raw> rows;
    std::vector<Op> requests;
    std::vector<int> hist;
    Raw e;
    int h=0;
    while(fread(&e,sizeof e,1,stdin)){
        U i=rows.size();
        rows.push_back(e);
        hist.push_back(h);
        h=((h<<1)|e.slow)&255;
        requests.push_back({e.tick+2,i,0});
        if(e.ex&&e.slow!=e.y){
            assert(e.ex>=e.tick+2);
            requests.push_back({e.ex,i,1});
        }
    }
    assert(feof(stdin));
    std::sort(requests.begin(),requests.end(),[](const Op&a,const Op&b){
        return std::tie(a.t,a.kind,a.i)<std::tie(b.t,b.kind,b.i);
    });
    for(U cap:{1,2,4,8,16})for(int policy:{0,1,2}){
        std::vector<bool> accept(rows.size());
        U slot=0;
        std::vector<Op> updates;
        int drops=0,omitted=0,lost=0;
        for(auto q:requests){
            bool score=q.i>=warm;
            if(q.kind&&!policy)continue;
            if(q.kind&&policy==2&&!accept[q.i]){omitted+=score;continue;}
            slot=std::max(slot,q.t);
            if(slot>=q.t+cap){
                if(score)(q.kind?lost:drops)++;
                continue;
            }
            if(!q.kind)accept[q.i]=true;
            q.t=slot++;
            updates.push_back(q);
        }
        for(int idx:{0,1}){
            auto key=[&](U i){return ((rows[i].pc>>2)^(idx?hist[i]:0))&2047;};
            U j=0;
            Array bank[2]{};
            for(U i=0;i<rows.size();i++){
                while(j<updates.size()&&updates[j].t<rows[i].tick){
                    auto a=updates[j++];
                    for(int w=0;w<2;w++)bank[w].apply(key(a.i),rows[a.i],a.kind,w,a.i>=warm);
                }
                if(i>=warm)for(auto &b:bank)b.read(key(i),rows[i]);
            }
            for(int w=0;w<=(policy>0);w++){
                const auto &b=bank[w];
                printf("%u,%d,%d,%d,%d,%d,%d,%d,%d\n",unsigned(cap),idx,policy+2*w,
                       b.dis,b.err,drops,omitted,lost,b.updates);
            }
        }
    }
}
