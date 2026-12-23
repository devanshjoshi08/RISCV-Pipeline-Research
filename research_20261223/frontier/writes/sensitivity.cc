// Build against the pinned pressure model without changing its original entry point.
#define main original_pressure_main
#include "pressure.cc"
#undef main
int main(int argc,char**argv){
    setenv("PACK","1",1);
    if(argc==1)return original_pressure_main(argc,argv);
    assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
    setenv("SP_ENGINE","1",1);setenv("WA_CACHE","2",1);
    int rob=getenv("ROB")?atoi(getenv("ROB")):384;
    int width=getenv("WIDTH")?atoi(getenv("WIDTH")):6;
    int cap=getenv("CAP")?atoi(getenv("CAP")):64;
    Graph g(n,rob,width,10,2);g.read(argv[1],true,false);
    Panel a(g,warm);a.ingest(argv[1]);
    for(auto [slots,port]:vector<pair<int,int>>{{16,2},{16,1},{8,2}}){
        for(int c:{cap,cap+8,cap+16,cap+32})a.eval(argv[2],c,port,false,"full",slots);
        for(auto mode:{"join","ordered","equal8","fresh","post"})a.eval(argv[2],cap,port,false,mode,slots,false,0,5,4,4);
        a.eval(argv[2],cap,port,false,"join",slots,false,0,5,4,0);
    }
    return 0;
}
