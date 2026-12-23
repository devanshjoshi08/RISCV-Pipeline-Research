#include "fill26.hh"
using namespace fill;
int main(int argc,char**argv){
    assert(argc>=3);Config c;
    int *params[]={&c.total,&c.warm,&c.width,&c.rob,&c.mshrs,&c.l2,&c.llc,&c.dram,&c.loads,&c.penalty,&c.forward,&c.rfo,&c.fold};
    for(int i=3;i<argc;i++)*params[i-3]=atoi(argv[i]);
    Dataset d(argv[1],c);Counters::header();
    std::vector<Policy> modes={{"broadcast",ALL,0}};
    for(int n:{1,2,3}){
        if(n>c.loads)continue;
        for(Rule r:{FIFO,AGE,USE,ORACLE}){
            std::string label=r==FIFO?"join":r==AGE?"age":r==USE?"users":"future";
            modes.push_back({label+std::to_string(n),r,n});
        }
        if(n==c.loads){
            modes.push_back({"bjoin",FIFO,n,true,true});
            modes.push_back({"bage",AGE,n,true,true});
            modes.push_back({"busers",USE,n,true,true});
            modes.push_back({"bfuture",ORACLE,n,true,true});
        }
    }
    modes.push_back({"chunk16",AGE,1,false,false,16});
    modes.push_back({"chunk32",AGE,1,false,false,32});
    if(std::getenv("WINDOW")){
        modes.resize(1);
        for(int n:{1,2,3}){
            if(n>c.loads)continue;
            for(Rule r:{FIFO,AGE,USE,CHAIN,ORACLE}){
                std::string label=r==FIFO?"join":r==AGE?"age":r==USE?"users":r==CHAIN?"chain":"future";
                modes.push_back({label+std::to_string(n),r,n,true,n==c.loads,0,3});
            }
        }
        modes.push_back({"lowhalf",AGE,c.loads,true,true,0,3,1});
        modes.push_back({"criticalhalf",AGE,c.loads,true,true,0,3,2});
        modes.push_back({"halfo",ORACLE,c.loads,true,true,0,3,2});
    }
    for(auto &p:modes){
        Kernel core(d,c,p);int elapsed=core.run();
        core.stats.print(argv[2],c,p,elapsed);
    }
}
