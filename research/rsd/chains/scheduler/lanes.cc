#include "../frontier/timing.hpp"
int main(){
    std::vector<std::array<I,2>> use;
    Event e;
    I count=0;
    while(fread(&e,sizeof e,1,stdin)){
        if(e.issue()>=use.size())use.resize(e.issue()+1);
        use[e.issue()][e.load()||((e.fields>>50)&1)]++;
        count+=e.end();
    }
    assert(feof(stdin)&&count==2400000);
    for(unsigned mem:{1u,0u}){
        I width=mem?8:16,peak=0,bad=0,excess=0,total=0;
        for(auto &row:use){
            I n=row[mem];
            total+=n;
            peak=std::max(n,peak);
            bad+=n>width;
            if(n>width)excess+=(n-width);
        }
        printf("%u %u %u %u ",total,peak,bad,excess);
    }
    puts("");
}
