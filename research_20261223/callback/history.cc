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
struct Trial{int form,path,pre,h,count;};
inline void fence(){asm volatile("dsb ish\nisb":::"memory");}
int main(int argc,char**argv){
    assert(argc==2);mt19937_64 rng(atoi(argv[1]));
    Call*call[]={pair0,pair1,list0,list1};
    Direct*prior[]={route,write,omit,route};
    List*past[]={indirect,fill,skip,indirect};
    vector<Trial> ex;
    for(int f:{0,1})for(int i:{0,1})for(int p=0;p<4;p++)for(int h:{32,63,64})for(int q:{2,16,128})ex.push_back({f,i,p,h,q});
    alignas(128) Table table,prep;
    puts("rep,ord,form,path,pre,h,start,n,sum,ns");
    for(int rep=0;rep<25;rep++){
        array<unsigned,K> perm;
        V data[K];
        for(unsigned j=0;j<K;j++){perm[j]=j;data[j]=rng()|1;}
        shuffle(perm.begin(),perm.end(),rng);
        V start=rng()&(K-1);
        shuffle(ex.begin(),ex.end(),rng);
        int ord=0;
        for(auto [form,path,pre,h,count]:ex){
            V expected=0,wanted=0;
            for(unsigned j=0;j<K;j++){
                auto idx=perm[j];bool hit=int(j)<h*int(K/64);
                bool now=pre==0?hit:pre==1;
                table.row[idx]={idx+(hit?0:K),data[idx]};
                prep.row[idx]={idx+(now?0:K),data[idx]};
                if(hit)expected+=data[idx];
                if(now)wanted+=data[idx];
            }
            auto fn=call[form*2+path];int n=K*count;
            V warm=fn(prep,start,1,16*K,0,prior[pre],past[pre],value);
            assert(warm==wanted*16);
            fence();auto begin=chrono::steady_clock::now();fence();
            V ans=fn(table,start,1,n,0,route,indirect,value);
            fence();auto stop=chrono::steady_clock::now();
            assert(ans==expected*count);
            auto ns=chrono::duration_cast<chrono::nanoseconds>(stop-begin).count();
            printf("%d,%d,%d,%d,%d,%d,%llu,%d,%llu,%lld\n",rep,ord++,form,path,pre,h,start,n,ans,ns);
        }
    }
}
