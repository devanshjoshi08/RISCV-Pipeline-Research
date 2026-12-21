#include "../frontier/timing.hpp"
#include <string>
#include <queue>
#include <cstdlib>
struct Task{I ready;bool stored;bool operator<(const Task &s)const{return ready>s.ready;}};
int main(int argc,char **argv){
    assert(argc==2);
    I cap=std::stoul(argv[1]);
    I issued=0,denied=0,callbacks=0,failed=0,peak=0,held=0,arch=0,requests=0,dropped=0,errors=0,lost_errors=0,wp=0;
    Event e;
    std::priority_queue<Task> jobs;
    while(fread(&e,sizeof e,1,stdin)){
        while(!jobs.empty()&&jobs.top().ready<=e.fetch()){
            if(jobs.top().stored){assert(held);held--;}
            else failed++;
            callbacks++;jobs.pop();
        }
        arch+=e.end();
        if(e.kind()!=3)continue;
        assert(e.end());
        bool drop=cap&&held==cap;
        if(!drop)held++;
        denied+=drop;issued++;
        peak=std::max(peak,held);
        jobs.push({e.ex(),!drop});
        if(arch>400000){
            requests++;dropped+=drop;
            errors+=bool(e.cost);lost_errors+=drop&&e.cost;wp+=e.cost;
        }
    }
    assert(feof(stdin)&&arch==2400000);
    printf("%u %u %u %u %u %u %u %u %u %u %u\n",cap,issued,denied,callbacks,failed,peak,requests,dropped,errors,lost_errors,wp);
}
