#include "ops.hh"
#include <algorithm>
#include <array>
#include <random>
#include <vector>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cassert>
using namespace std;
struct Experiment{int form,path,kind,h;V stride;};
inline void fence(){asm volatile("dsb ish\nisb":::"memory");}
int main(int argc,char**argv){
    assert(argc==2);mt19937_64 rng(atoi(argv[1]));
    Call*call[]={pair0,pair1,list0,list1,returned};
    Direct*directs[]={omit,write,route};
    List*lists[]={skip,fill,indirect};
    vector<Experiment> ex;
    for(int h:{0,1,16,32,48,60,63,64})for(V stride:{1,453}){
        for(int kind=0;kind<3;kind++)for(int form:{0,1})for(int path:{0,1})ex.push_back({form,path,kind,h,stride});
        ex.push_back({2,0,0,h,stride});
    }
    alignas(128) Table table;
    puts("rep,ord,form,path,kind,h,stride,start,n,sum,ns");
    for(int rep=0;rep<17;rep++){
        array<unsigned,K> perm;
        V data[K];
        for(unsigned j=0;j<K;j++){perm[j]=j;data[j]=rng()|1;}
        shuffle(perm.begin(),perm.end(),rng);
        V start=rng()&(K-1);
        shuffle(ex.begin(),ex.end(),rng);
        int ord=0;
        for(auto [form,path,kind,h,stride]:ex){
            V expected=0;
            for(unsigned j=0;j<K;j++){
                auto idx=perm[j];bool hit=int(j)<h*int(K/64);
                table.row[idx]={idx+(hit?0:K),data[idx]};
                if(hit)expected+=data[idx];
            }
            auto fn=call[form*2+path];
            auto a=directs[kind];auto b=lists[kind];
            V warm=fn(table,start,stride,W,0,a,b,value);
            assert(warm==expected*(W/K));
            fence();auto begin=chrono::steady_clock::now();fence();
            V ans=fn(table,start,stride,N,0,a,b,value);
            fence();auto stop=chrono::steady_clock::now();
            assert(ans==expected*(N/K));
            auto ns=chrono::duration_cast<chrono::nanoseconds>(stop-begin).count();
            printf("%d,%d,%d,%d,%d,%d,%llu,%llu,%d,%llu,%lld\n",rep,ord++,form,path,kind,h,stride,start,N,ans,ns);
        }
    }
}
