#include "loop.hpp"
#include "hyst.hpp"
#include <cassert>
#include <random>
#include <vector>
#include <iostream>
struct HystTageTest{
    static void test(){
        HystTage h;
        for(unsigned i=0;i<512;i++)assert(h.bias(i)==2);
        h.writeBias(7,true);
        for(unsigned i=0;i<512;i++)assert(h.bias(i)==(i<8?3:2));
        h.writeBias(8,false);
        assert(h.bias(8)==1 && h.bias(9)==3 && h.bias(7)==3 && h.bias(16)==2);
        h.writeBias(8,false);assert(h.bias(8)==0 && h.bias(9)==2);
    }
};
static void checkLoop(unsigned period,bool body) {
    LocalLoop l;
    constexpr unsigned pc=0x1218;
    for(unsigned i=0;i<1000&&!l.find(pc);i++)l.train(pc,!body,body);
    assert(l.find(pc));
    // Isolated in-order loop including initial learning and confidence.
    for(int j=0;j<21;j++){
        for(unsigned i=1;i<=period;i++){
            const bool y=body^(i==period);
            const bool pred=l.predict(pc,body);
            if(j>17)assert(pred==y);
            l.advance(pc,y);
            l.train(pc,y,body);
        }
        assert(l.find(pc)->observed==0);
    }
    assert(l.find(pc)->ready());
    for(unsigned i=0;i<period-1;i++)l.advance(pc,body);
    assert(l.predict(pc,body)!=body);
    l.restore();
    assert(l.predict(pc,body)==body);
    l.train(pc,!body,body);assert(!l.find(pc));
}
int main(){
    HystTageTest::test();
    for(auto p:{3u,4u,16u,30u,101u,128u,1023u})for(bool b:{true,false})checkLoop(p,b);
    LocalLoop l;std::mt19937 g(717);
    for(unsigned i=0;i<1000000;i++){
        const unsigned pc=((g()&63u)+0x400)<<2;
        auto b=g()&1;
        auto y=l.predict(pc,b);
        l.advance(pc,y);
        if((g()&31u)==0)l.restore();
        l.train(pc,g()&1,b);
        for(auto &s:l.entries){
            assert(s.choose<=7 && s.age<=15 && s.live<=1023 && s.observed<=1023 && s.trip<=1023 && s.tag<4096 && s.conf<=15);
        }
    }
    std::cout<<"Bias sharing, both body directions at seven trip lengths, speculative resync and 1000000 bound checks passed.\n";
}
