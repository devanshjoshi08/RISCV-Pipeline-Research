#include "hints26.hh"
int main(int argc,char**argv){
    assert(argc>=3);Config c;int wait=argc>=4?atoi(argv[3]):4;
    if(argc>=5)c.total=atoi(argv[4]);if(argc>=6)c.warm=atoi(argv[5]);
    Dataset d(argv[1],c);hint::Index i(argv[1],d,c);summary::Map meta(argv[1],i);
    std::cout<<"name,roi,mode,cycles,wait,redirects,near,bit,known,observed,stored,exact,abc,abcok,unchanged,zero,line,bitnz,nosame\n";
    Policy ref{"broadcast",ALL,0};
    for(int mode=0;mode<summary::END;mode++){
        Kernel core(d,c,ref);summary::Trial obs(meta,wait,mode);core.obs=&obs;
        int elapsed=core.run();
        std::cout<<argv[2]<<","<<c.total-c.warm<<","<<summary::names[mode]<<","<<elapsed<<","<<wait;
        for(U x:{obs.redirects,obs.near,obs.bit,obs.known,obs.observed,obs.stored,obs.exact,obs.abc,obs.abcok,obs.unchanged,obs.zero,obs.line,obs.bitnz,obs.nosame})std::cout<<","<<x;
        std::cout<<"\n";
    }
}
