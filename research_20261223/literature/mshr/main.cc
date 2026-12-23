#include "hooked.hh"
#include "reference.hh"
using namespace fill;
int main(int argc,char**argv){
    assert(argc==8);
    Config c;
    c.total=std::atoi(argv[3]);c.warm=std::atoi(argv[4]);c.rfo=std::atoi(argv[5]);
    c.dram=std::atoi(argv[6]);c.rob=std::atoi(argv[7]);
    // setup() in the supplied TAGE-SC-L is empty. Always run the unmodified
    // kernel in a fresh process to give it the same initial predictor state.
    if(std::getenv("MSHR_REFERENCE")){
        reference::Config a;
        a.total=c.total;a.warm=c.warm;a.rfo=c.rfo;a.dram=c.dram;a.rob=c.rob;a.mshrs=16;
        reference::Dataset f(argv[1],a);reference::Policy q{"broadcast",reference::ALL,0};
        reference::Kernel r(f,a,q);
        std::cout<<r.run()<<'\n';return 0;
    }
    Dataset d(argv[1],c);
    const int skipped=extra_reads;
    Policy p{"broadcast",ALL,0};
    std::cout<<"trace,measured,extra_reads,rfo,dram,rob,mode,tag_limit,line_limit,lines_per_tag,banks,cycles,allocations,store_alloc,dropped_rfo,blocked,stallcycles,over16cycles,peak,active_integral,tag_integral,full_tag_cycles,coalesce\n";
    struct Mode {const char* name;int ntags,lines,shift=0,banks=1;};
    std::vector<Mode> modes={{"fixed16",16,16},{"one16",16,48},{"fixed24",24,24},{"fixed48",48,48},
       {"pair16",16,48,1},{"quad16",16,48,2},{"oct16",16,48,3},{"wide16",16,48,4},
       {"bank16",16,48,0,4},{"bankoct",16,48,3,4}};
    if(std::getenv("EXTEND"))modes.insert(modes.end(),{{"fixed20",20,20},{"fixed32",32,32},{"oct12",12,48,3},{"page12",12,48,6},{"bank24",24,48,0,4}});
    int flat=0;
    for(auto &m:modes){
        c.mshrs=m.lines;
        Kernel k(d,c,p);auto&g=k.gate;
        g.ntags=m.ntags;g.shift=m.shift;g.nbanks=m.banks;
        int t=k.run();
        if(m.name==std::string("fixed16")){assert(!flat||t==flat);flat=t;}
        if(m.name==std::string("one16"))assert(t==flat);
        assert(g.alloc==k.stats.alloc);
        std::cout<<argv[2]<<','<<c.total-c.warm<<','<<skipped<<','<<c.rfo<<','<<c.dram<<','<<c.rob<<','<<m.name
          <<','<<m.ntags<<','<<m.lines<<','<<(1<<m.shift)<<','<<m.banks<<','<<t<<','<<g.alloc<<','<<k.stats.allocwr<<','<<g.loss
          <<','<<k.stats.blocked<<','<<k.stats.stall<<','<<g.over16<<','<<g.peak<<','<<g.active<<','<<g.tags<<','<<g.busy<<','<<g.reuse<<'\n';
    }
}
