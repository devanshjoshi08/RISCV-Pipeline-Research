// Independent absolute-time calendar. No modulo arithmetic in the reference.
#include <cstdint>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <map>
#include <random>
#include "resource_schedule.h"
using U=uint64_t;
static unsigned errors=0,checks=0;
static void expect(U actual,U correct){checks++;errors+=actual!=correct;}
int main(int argc,char **argv){
    assert(argc==2);
    bool fixed=std::atoi(argv[1]);
    {
        resource_schedule s(1);
        s.advance_base_cycle(300);
        expect(s.schedule(300),300);
        expect(s.schedule(601),601);
        expect(s.try_schedule(300),301);
    }
    {
        resource_schedule s(1);
        expect(s.schedule(512),512);
        expect(s.schedule(0),0);
        expect(s.try_schedule(256),256);
    }
    unsigned directed=errors;
    for(U width:{1,2,8,16}){
        resource_schedule test(width);
        U base=0;
        std::map<U,U> ref;
        std::mt19937_64 rng(44107);
        for(unsigned i=0;i<100000;i++){
            if(i%16==0){
                base+=rng()%19;
                test.advance_base_cycle(base);
                ref.erase(ref.begin(),ref.lower_bound(base));
            }
            U t=base+(rng()%8?rng()%96:rng()%4096);
            U u=t;
            while(ref[u]>=width)u++;
            expect(test.try_schedule(t),u);
            U bound=(rng()%4)?MAX_CYCLE:rng()%3;
            bool ok=u-t<=bound;
            expect(test.schedule(t,bound),ok?u:MAX_CYCLE);
            if(ok)ref[u]++;
        }
    }
    printf("fixed=%d checks=%u directed_mismatches=%u total_mismatches=%u\n",fixed,checks,directed,errors);
    if(fixed)assert(!errors);else assert(directed==2&&errors>=2);
}
