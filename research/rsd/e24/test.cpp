#include "VCompactDirection.h"
#include "VCompactDirection___024root.h"
#include "../compact/tage.hpp"
#include <iostream>
#include <random>
#include <cassert>
#ifdef NDEBUG
#error checks_required
#endif
#define STATE(item) dut.rootp->CompactDirection__DOT__##item
struct CompactTageTest{
    static void compare(VCompactDirection &dut, CompactTage &ref,unsigned cycle){
        assert(STATE(age)==ref.age && STATE(rnd)==ref.random);
        for(int i=0;i<512;i++)assert(STATE(base)[i]==ref.base[i]);
        for(int i=0;i<8;i++)assert(STATE(prefer)[i]==ref.preferAlt[i]);
        for(int i=0;i<64;i++){
            unsigned value[4]={STATE(t0)[i],STATE(t1)[i],STATE(t2)[i],STATE(t3)[i]};
            for(int j=0;j<4;j++){
                const auto &e=ref.bank[j][i];
                unsigned expected=(e.tag<<5)|(e.valid<<4)|(e.useful<<3)|e.ctr;
                if(expected!=value[j]){
                    std::cerr<<"Mismatch at "<<cycle<<" bank "<<j<<" row "<<i
                             <<" expected "<<expected<<" got "<<value[j]<<"\n";
                    std::abort();
                }
            }
        }
    }
};
int main(){
    VCompactDirection dut;
    CompactTage ref;
    dut.rst=1; dut.clk=0;dut.service=0;
    for(unsigned i=0;i<512;i++){
        dut.reset_index=i;dut.clk=0;dut.eval();dut.clk=1;dut.eval();
    }
    CompactTageTest::compare(dut,ref,0);
    dut.rst=0;
    std::mt19937 rng(12345);
    unsigned writes=0;
    for(unsigned i=1;i<=300000;i++){
        dut.clk=0;
        dut.service=(rng()&7)!=0;
        uint32_t pc=(rng()<<2)&((i%1000<900)?0x3c:0xfffffffc);
        uint32_t hist=rng()&((i%1000<900)?0xff:0x3fffffff);
        dut.update_pc=pc;dut.update_h=hist;dut.taken=rng()&1;
        dut.fetch_pc=(i%2?pc:rng()<<2);
        dut.fetch_h=(i%2?hist:rng()&0x3fffffff);
        dut.eval();
        unsigned actual=dut.directions;
        unsigned expected=ref.predict(dut.fetch_pc,dut.fetch_h)|(ref.predict(dut.fetch_pc+4,dut.fetch_h)<<1);
        assert(actual==expected);
        dut.clk=1;dut.eval();
        if(dut.service){ref.train(pc,hist,dut.taken);writes++;}
        CompactTageTest::compare(dut,ref,i);
    }
    std::cout<<"Passed 300000 states of 4096 bits, 600000 predictions and "<<writes<<" services.\n";
}
