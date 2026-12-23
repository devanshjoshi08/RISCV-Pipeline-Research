#include "sketch.hpp"
#include <vector>
#include <unordered_map>
#include <string>
#include <iostream>
using namespace tiny;
using namespace std;
struct Entries{
    const Event*data[2][4]{};
    U test(const Event&e){
        U out=0;int y=e.flags&1;
        for(auto p:data[!y])if(p)
            for(int j=0;j<G;j++)if(p->keys[j]==e.keys[j])out|=veto(j);
        for(int k=3;k;k--)data[y][k]=data[y][k-1];
        data[y][0]=&e;return out;
    }
};
int main(int argc,char**argv){
    assert(argc==4);FILE*f=fopen(argv[1],"rb");assert(f);
    fseek(f,0,SEEK_END);auto n=ftell(f);rewind(f);assert(n%sizeof(Event)==0);
    vector<Event> input(n/sizeof(Event));vector<U> oracle;
    assert(fread(input.data(),sizeof(Event),input.size(),f)==input.size()&&!fclose(f));
    unordered_map<U,Entries> recent;
    I skip=stoul(argv[3]);
    long proposals=0,matched=0;
    for(auto&e:input){
        auto mask=recent[e.pc].test(e);oracle.push_back(mask);
        if(e.n>=skip){
            proposals+=popcount(e.placed);
            matched+=popcount(e.placed&mask);
        }
    }
    for(int k=1;k<N;k++){
        Map filter(k);long hit=0,wrong=0,total=0,events=0;
        for(size_t j=0;j<input.size();j++){
            auto&e=input[j];U denied=filter.access(e);
            if(e.n<skip)continue;
            U last=denied&e.placed;total+=popcount(last);events+=last!=0;
            hit+=popcount(last&oracle[j]);wrong+=popcount(last&~oracle[j]);
        }
        cout<<argv[2]<<','<<cfg[k].name<<','<<cfg[k].bits()<<','<<proposals<<','<<matched<<','<<total<<','<<hit<<','<<wrong<<','<<events<<','<<filter.count<<','<<filter.hits<<','<<filter.trained<<','<<filter.evict<<'\n';
    }
}
