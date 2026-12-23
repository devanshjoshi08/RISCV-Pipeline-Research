#include "early26.hh"
int main(int argc,char**argv){
    assert(argc>=3);Config c;
    if(argc>=4)c.total=atoi(argv[3]);if(argc>=5)c.warm=atoi(argv[4]);
    Dataset d(argv[1],c);hint::Index i(argv[1],d,c);
    std::cout<<"name,roi,mode,cycles,cond,err,ancestor,one,word,z,b,wrong_z,wrong_b,redirects,near,zero,older,single,blocked\n";
    Policy ref{"broadcast",ALL,0};
    std::vector<hint::Mode> modes={{"base",hint::BASE,4},{"allbranch",hint::PERFECT,0}};
    for(int wait:{4,10,20}){
        for(auto [rule,name]:std::vector<std::pair<hint::Rule,std::string>>{{hint::ALL,"miss"},{hint::SOLO,"solo"},{hint::WORD,"word"},{hint::ZERO,"zero"},{hint::BIT,"bit"}})
            modes.push_back({name+std::to_string(wait),rule,wait});
    }
    for(auto &p:modes){
        Kernel core(d,c,ref);hint::Trial obs(i,p);core.obs=&obs;
        int elapsed=core.run();
        std::cout<<argv[2]<<","<<c.total-c.warm<<","<<p.label<<","<<elapsed;
        for(U x:{i.cond,i.err,i.ancestor,i.one,i.word,i.z,i.b,i.wrong_z,i.wrong_b,obs.redirects,obs.near,obs.zero,obs.older,obs.single,obs.blocked})std::cout<<","<<x;
        std::cout<<"\n";
    }
}
