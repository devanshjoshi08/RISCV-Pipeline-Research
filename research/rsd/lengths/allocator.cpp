// Post hoc propagation test, normalized against the exact default in screen.cpp.
#include "../compact/tage.hpp"
#include "../e23/phase.hpp"
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Enable assertions
#endif
using U=std::uint32_t;
using B=std::uint8_t;
struct Event { U pc,pos; B y; };
struct CompactTageTest {
    static B advance(B x) { return B((x>>1)^((x&1u)?0xb8u:0u)); }
    static void run(const std::vector<Event>& events,const std::string& name,
                    unsigned warm,bool lock,int offset) {
        CompactTage raw, phase;
        Phase q(30,22,2,1);
        B sample=raw.random;
        assert(sample==0x5b);
        for (int j=0;j<offset;++j) sample=advance(sample);
        raw.random=phase.random=sample;
        U a=0,b=0,n=0,miss=0,test=0,keys=0,fix=0,cost=0,here=0,hurt=0,drift=0;
        for (auto e:events) {
            if (lock) raw.random=phase.random=sample;
            if (e.pos>warm) {
                bool u=raw.predict(e.pc,a)!=e.y, v=phase.predict(e.pc,b)!=e.y;
                ++n; misses(u,v,a!=b,miss,test,keys,fix,cost,here,hurt);
                drift+=raw.random!=phase.random;
            }
            raw.train(e.pc,a,e.y);
            phase.train(e.pc,b,e.y);
            if (lock) sample=advance(sample);
            a=((a<<1u)|e.y)&q.mask;
            b=q.next(b,e.y);
            assert(q.decode(b)==(a&q.low));
        }
        assert(miss+cost==test+fix);
        if(lock) assert(!drift);
        std::cout<<name<<','<<(lock?"conditional":"allocation")<<','<<offset<<','
                 <<n<<','<<miss<<','<<test<<','<<keys<<','<<fix<<','<<cost<<','
                 <<here<<','<<hurt<<','<<drift<<'\n';
    }
    static void misses(bool u, bool v, bool changed,U &miss,U &test,U &keys,
                       U &fix,U &cost,U &here,U &hurt) {
        miss+=u; test+=v; keys+=changed;
        fix+=u&&!v; cost+=!u&&v;
        here+=changed&&u&&!v; hurt+=changed&&!u&&v;
    }
};
int main(int argc,char**argv) {
    assert(argc>2);
    U warm=std::stoul(argv[1]);
    std::cout<<"program,advance_on,offset,branches,raw_misses,phase_misses,changed_key,corrected,regressed,corrected_changed,regressed_changed,different_replacement_state\n";
    for(int j=2;j<argc;++j) {
        std::string name=argv[j];
        name=name.substr(name.rfind('/')+1); name.resize(name.size()-3);
        std::vector<Event> stream;
        std::ifstream f(argv[j],std::ios::binary);
        Event t{};
        while(f.read(reinterpret_cast<char*>(&t),9)) {
            assert(t.y<2 && !(t.pc&3) && (stream.empty()||t.pos>stream.back().pos));
            stream.push_back(t);
        }
        assert(f.eof()&&!f.gcount()&&!stream.empty());
        for(bool lock:{false,true})
          for(int off:{0,64,128,192}) CompactTageTest::run(stream,name,warm,lock,off);
    }
}
