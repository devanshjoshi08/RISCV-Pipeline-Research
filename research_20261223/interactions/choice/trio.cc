#include <cassert>
#include <cstdio>
#include <array>
#include <algorithm>
#include <numeric>
#include <random>
#include <cstdlib>
#include <chrono>
#include <vector>
#include <cstdint>
#include <zlib.h>
using namespace std;
using Clock=chrono::steady_clock;
struct Count{uint64_t sum,used;};
using Kernel=Count(uint64_t,const uint8_t*);
extern "C" Kernel sel1,sel2,sel4,inc1,inc2,inc4,bit1,bit2,bit4,br1,br2,br4,keySel,keyInc,keyBit,keyBr;
static Kernel* functions[]={sel1,sel2,sel4,inc1,inc2,inc4,bit1,bit2,bit4,br1,br2,br4,keySel,keyInc,keyBit,keyBr};
using U=uint32_t;
using L=uint64_t;
int main(int argc,char**argv){
    assert(argc==4);
    const char*names[]={"sel","inc","bit","br"};
    vector<L>edges;
    vector<U>labels;
    constexpr U count=262144;
    mt19937 rng(atoi(argv[3]));
    gzFile f=gzopen(argv[1],"rb");assert(f);gzbuffer(f,1<<18);char buf[1024];
    while(edges.size()<count&&gzgets(f,buf,sizeof(buf))){
        if(buf[0]=='#')continue;
        char*s;U a=strtoul(buf,&s,10),b=strtoul(s,&s,10);
        edges.push_back((L(a)<<32)|b);labels.push_back(a);labels.push_back(b);
    }
    assert(gzclose(f)==Z_OK&&edges.size()==count);
    sort(edges.begin(),edges.end());sort(labels.begin(),labels.end());labels.erase(unique(labels.begin(),labels.end()),labels.end());
    auto remap=[&](U x){return U(lower_bound(labels.begin(),labels.end(),x)-labels.begin());};
    vector<uint8_t> data;data.reserve(6*count+3);
    L sum=0;U freq[2][3]{},maxA=0;
    auto put=[&](U x,int lane){
        sum+=x;int n=0;
        while(x>127){data.push_back((x&127)|128);n++;x>>=7;}
        data.push_back(x);assert(n<3);freq[lane][n]++;
    };
    U prevA=0,prevB=0;
    for(auto y:edges){
        U a=remap(U(y>>32)),b=remap(U(y));
        if(a!=prevA)prevB=0;
        assert(a>=prevA&&b>=prevB);
        maxA=max(maxA,a-prevA);
        put(a-prevA,0);put(b-prevB,1);prevA=a;prevB=b;
    }
    for(int j=0;j<3;j++)data.push_back(0);
    vector<int>order(maxA<128?16:12);iota(order.begin(),order.end(),0);
    puts("graph,round,order,mode,unroll,n,bytes,firstmax,a1,a2,a3,b1,b2,b3,sum,ns");
    for(int trial=-2;trial<25;++trial){
        shuffle(order.begin(),order.end(),rng);
        int index=0;
        for(int code:order){
            auto start=Clock::now();auto out=functions[code](count*2,data.data());auto end=Clock::now();
            assert(out.sum==sum&&out.used==data.size()-3);
            if(trial>=0){
                printf("%s,%d,%d,%s,%d,%u,%zu,%u",argv[2],trial,index,names[code<12?code/3:code-12],code<12?1<<(code%3):0,count*2,data.size()-3,maxA);
                for(auto&row:freq)for(auto value:row)printf(",%u",value);
                printf(",%llu,%lld\n",out.sum,chrono::duration_cast<chrono::nanoseconds>(end-start).count());
            }
            index++;
        }
    }
}
