#include <cstdint>
#include <vector>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <array>
#include <random>
using namespace std;
using Kernel=uint64_t(uint32_t,const uint8_t*);
extern "C" Kernel depSel,depInc,depAdc,depBr,depRev,depSet,indSel,indInc,indAdc,indBr;
static Kernel* funcs[]={depSel,depInc,depAdc,depBr,depRev,depSet,indSel,indInc,indAdc,indBr};
static const char* names[]={"sel","inc","adc","br","rev","set","indsel","indinc","indadc","indbr"};
using Clock=chrono::steady_clock;
uint64_t check(const vector<uint8_t>&data){
    uint32_t count=data.size(),x=11,lo=0,hi=0;
    for(auto threshold:data){
        for(int j=0;j<12;j++)x=x*3+17;
        x&=127;hi+=x;
        x=count+(x>=threshold);lo+=x;count--;
    }
    return uint64_t(hi)<<32|lo;
}
int main(int argc,char**argv){
    int rounds=argc>1?atoi(argv[1]):23,n=argc>2?atoi(argv[2]):16384,seed=argc>3?atoi(argv[3]):42817;
    assert(rounds>=1&&rounds<=64&&n>=1024&&n<=131072);
    mt19937 rng(seed);
    vector<uint8_t> data(n);
    array<int,10>order{};
    array<int,8>pattern={0,1,2,3,4,5,6,7};
    string label[]={"lo","hs","alt","blocks","rand","rare64","rare1024","rare1"};
    for(int i=0;i<10;i++)order[i]=i;
    puts("round,pattern,n,changes,hs,order,mode,phase,result,ns");
    for(int r=-1;r<rounds;r++){
        shuffle(pattern.begin(),pattern.end(),rng);
        for(int p:pattern){
            if(argc>4&&p!=atoi(argv[4]))continue;
            int changes=0,count=0;
            for(int i=0;i<n;i++){
                bool k=false;
                switch(p){
                    case 0:k=false;break;
                    case 1:k=true;break;
                    case 2:k=i&1;break;
                    case 3:k=(i>>11)&1;break;
                    case 4:k=(rng()&1)!=0;break;
                    case 5:k=(rng()&63)==0;break;
                    case 6:k=(rng()&1023)==0;break;
                    case 7:k=i==n/2;break;
                }
                data[i]=k?0:255;changes+=i>0&&data[i]!=data[i-1];count+=k;
            }
            auto expected=check(data);
            shuffle(order.begin(),order.end(),rng);
            int serial=0;
            for(int id:order){
                for(int phase=0;phase<4;phase++){
                    auto begin=Clock::now();
                    auto result=funcs[id](n,data.data());
                    auto end=Clock::now();
                    assert(result==expected);
                    if(r>=0)printf("%d,%s,%d,%d,%d,%d,%s,%d,%llu,%lld\n",r,label[p].c_str(),n,changes,count,serial,names[id],phase,result,chrono::duration_cast<chrono::nanoseconds>(end-begin).count());
                }
                ++serial;
            }
        }
    }
}
