#include "cert.h"
int main(int argc,char** argv)try {
    require(argc>=4,"v2cert SKIP END id=trace ...");
    CertStat::header();int skip=stoi(argv[1]),end=stoi(argv[2]);
    for(int i=3;i<argc;i++){
        string arg=argv[i];size_t pos=arg.find('=');string f=arg.substr(pos+1);
        bool arm=f.ends_with(".gz");
        vector<Engine> engines;
        for(auto [d,b,t]:{array{0,0,30},array{64,0,30},array{64,1,30},array{64,1,8}})engines.emplace_back(arm,skip,d,b,t);
        if(arm){
           Reader reader(f);Inst a;
           for(int j=1;j<=end;j++){require(reader.next(a),"short CBP");for(auto& r:engines)r.cbp(j,a);}
        } else {
           V2Reader reader(f);int n=reader.scan(end,[&](int j,const V2&a){for(auto& r:engines)r.v2(j,a);});
           require(n==end,"short v2");
        }
        for(auto& r:engines)r.total.report(arg.substr(0,pos),arm,r.delay,r.bytes,r.threshold);
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
