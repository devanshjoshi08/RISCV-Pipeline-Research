#include <cassert>
#include <cstdio>
#include <array>
#include <algorithm>
#include <random>
#include <cstdlib>
#include <chrono>
#include <vector>
#include <cstdint>
using namespace std;
using Clock=chrono::steady_clock;
struct Count {uint64_t sum,used;};
using Kernel=Count(uint64_t,const uint8_t*);
extern "C" Kernel sel1,sel2,sel4,inc1,inc2,inc4,bit1,bit2,bit4,br1,br2,br4,adc1,adc2,adc4,rev1,rev2,rev4;
static Kernel* functions[]={sel1,sel2,sel4,inc1,inc2,inc4,bit1,bit2,bit4,br1,br2,br4,adc1,adc2,adc4,rev1,rev2,rev4};
int main(int argc,char**argv){
    assert(argc==4);
    int pattern=atoi(argv[1]),count=atoi(argv[2]),seed=atoi(argv[3]);
    assert(count>=1024&&count<=131072&&count%4==0&&pattern>=0&&pattern<11);
    const char*names[]={"sel","inc","bit","br","adc","rev"};
    mt19937 rng(seed);
    vector<uint8_t> data;data.reserve(2*count+1);
    array<int,18>order{};
    for(int i=0;i<18;i++)order[i]=i;
    puts("pattern,n,seed,round,order,mode,unroll,phase,bytes,sum,ns");
    for(int trial=-2;trial<23;++trial){
        data.clear();uint64_t sum=0;bool prev=false;
        for(int i=0;i<count;++i){
            bool high=pattern==0?false:pattern==1?true:pattern==2?(i&1):pattern==3?(i&2):pattern==4?(rng()&1):((i&1)^(i==count/2));
            if(pattern==6)high=i%2?!prev:(rng()&1);
            if(pattern==7)high=i%2?prev:(rng()&1);
            if(pattern==8)high=i%2?(rng()&1):false;
            if(pattern==9)high=i%2?(rng()&1):true;
            if(pattern==10)high=i%2?(rng()&1):bool(i&2);
            prev=high;
            uint32_t value=high?(128+rng()%(16384-128)):rng()%128;
            data.push_back((value&127)|(high?128:0));
            if(high)data.push_back(value>>7);
            sum+=value;
        }
        data.push_back(0);
        shuffle(order.begin(),order.end(),rng);
        int serial=0;
        for(int j:order){
            for(int phase=0;phase<4;++phase){
                auto start=Clock::now();
                auto out=functions[j](count,data.data());
                auto stop=Clock::now();
                assert(out.sum==sum&&out.used==data.size()-1);
                if(trial>=0)printf("%d,%d,%d,%d,%d,%s,%d,%d,%llu,%llu,%lld\n",pattern,count,seed,trial,serial,names[j/3],1<<(j%3),phase,out.used,out.sum,chrono::duration_cast<chrono::nanoseconds>(stop-start).count());
            }
            serial++;
        }
    }
}
