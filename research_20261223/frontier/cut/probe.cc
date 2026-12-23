#include "aging.hh"
#include "override.hh"
#include "couple.hh"
#include "service.hh"
#include "flight.hh"
#include "head.hh"
using namespace cut;
int main(int argc,char**argv){
    assert(argc==5);
    int n=atoi(argv[4]),warm=n/3;
    Graph g(n,getenv("ROB")?atoi(getenv("ROB")):384,getenv("WIDTH")?atoi(getenv("WIDTH")):6,getenv("REDIRECT")?atoi(getenv("REDIRECT")):10,2);
    g.read(argv[1],atoi(argv[3])!=0,bool(getenv("FLAT")));
    if(getenv("NOFILL")||getenv("NOSTORE")){
        for(int i=1;i<=g.n;++i){
            if(getenv("NOFILL"))g.recs[i].fill=0;
            if(getenv("NOSTORE"))g.recs[i].store=0;
            g.times[i]=g.step(i,g.times);
        }
    }
    if(getenv("HEAD")){head(g,argv[2],warm);return 0;}
    if(getenv("FLIGHT")){flight(g,argv[2],warm);return 0;}
    if(getenv("SERVICE")){service(g,argv[2],warm);return 0;}
    if(getenv("COUPLE")){couple(g,argv[2],warm);return 0;}
    g.costs(1,warm);g.costs(warm+1,n,bool(getenv("CHECK")));
    if(getenv("OVERRIDE")){override_test(g,argv[2],warm);return 0;}
    if(getenv("AGING")){aging(g,argv[2],warm);return 0;}
    if(getenv("SCORES")){evaluate(g,argv[2],warm);return 0;}
    long b=0,m=0,delayed=0,cost=0,res=0,zero=0,late=0,latezero=0,exposed=0,avail=0,available=0;
    vector<unsigned char>a(n+1);
    for(auto&e:g.events){
        if(e.i<=warm||e.i>=n)continue;
        ++b;
        if(e.miss){
            m++;a[e.i]=1;
            cost+=e.cost;delayed+=e.delayed;res+=e.res;
            zero+=e.cost==0;late+=e.res>=16;latezero+=e.res>=16&&!e.cost;
            exposed+=e.cost>=16;
            avail+=e.res-2;
            available+=e.delayed>=8;
        }
    }
    int saved=g.times[n].ret-g.run(n,a);
    cout<<argv[2]<<','<<n-warm<<','<<g.times[n].ret-g.times[warm].ret<<','<<b<<','<<m<<','<<res<<','<<cost<<','<<delayed<<','<<zero<<','<<late<<','<<latezero<<','<<exposed<<','<<avail<<','<<available<<','<<saved<<'\n';
}
