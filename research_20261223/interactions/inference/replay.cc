#include "cache.hh"
#include <sstream>
#include <zlib.h>
struct Dpc {
    U pc;
    uint8_t meta[8];
    U dst[2],src[4];
};
static_assert(sizeof(Dpc)==64);
void replay_dpc(const char*path,const char*label){
    auto f=gzopen(path,"rb");if(!f)throw std::runtime_error(path);
    gzbuffer(f,262144);
    std::vector<Event> e;
    for(int n=1;n<=1500000;n++){
        Dpc r;
        if(gzread(f,&r,sizeof(r))!=sizeof(r))throw std::runtime_error("DPC short input");
        for(auto a:r.src)if(a)e.push_back({r.pc,I(a>>6),n,0,INT_MAX,false});
        for(auto a:r.dst)if(a)e.push_back({r.pc,I(a>>6),n,0,INT_MAX,true});
    }
    gzclose(f);
    simulate(e,label,{},1,1500000,100000);
}
int main(int argc,char**argv){
    header();
    if(argc==3){replay_dpc(argv[1],argv[2]);return 0;}
    std::string label,line;
    while(std::getline(std::cin,line)){
        if(line.empty()||line[0]=='#')continue;
        std::istringstream row(line);Shape s{};int mask=1;
        if(!(row>>label>>s.m>>s.n>>s.k>>s.mr>>s.nr>>s.nc>>s.order>>s.offset>>s.ashift>>s.cshift>>mask))
            throw std::runtime_error("bad shape: "+line);
        Replay trace;trace.run(s);
        for(int kind=0;kind<=4;kind++)if((mask>>kind)&1){
            auto stream=split(trace,kind);
            simulate(stream,label,s,kind,trace.instructions,0);
        }
        std::cout.flush();
    }
}
