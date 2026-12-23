#include "fragments.hh"
#include <algorithm>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using namespace dyad;
int main(){
    mt19937_64 random(17409);
    cout<<"region,count,alphabet,roundtrips,drop_checks\n";
    for(int width:{8,16,32,64}){
        vector<u64>possible;
        for(int b=0;b<width;++b)for(int n=1;b+n<=width;n*=2)
            if(natural(b,n))possible.push_back(span(b,n));
        auto full=span(0,width);
        for(int k=1;k<=4;++k){
            long checks=0,drop=0;
            for(int c=0;c<offset[k+1];++c){
                Parts x=unpack(full,c);
                assert(c==encode(x,int(count_if(x.begin(),x.end(),[](auto a){return a!=0;}))));
            }
            auto test=[&](const Parts&p,u64 mask){
                int c=encode(p,k);auto z=unpack(mask,c);
                assert(p==z);++checks;
                for(int i=0;i<k;++i)for(int j=i+1;j<=k;++j){
                    Parts q{};u64 unionmask=0;
                    for(int x=i;x<j;++x){q[x-i]=z[x];unionmask|=z[x];}
                    assert(q==unpack(unionmask,encode(q,j-i)));++drop;
                }
            };
            if(width<=16){
                auto walk=[&](auto&self,Parts p,u64 mask,int i)->void{
                    if(i==k){test(p,mask);return;}
                    for(u64 a:possible)if(!(mask&a)){p[i]=a;self(self,p,mask|a,i+1);}
                };
                walk(walk,Parts{},0,0);
            }else{
                while(checks<10000){
                    Parts p{};u64 mask=0;int j=0;
                    for(;j<k;++j){
                        auto a=possible[random()%possible.size()];if(mask&a)break;
                        p[j]=a;mask|=a;
                    }
                    if(j==k)test(p,mask);
                }
            }
            cout<<width<<','<<k<<','<<offset[k+1]<<','<<checks<<','<<drop<<'\n';
        }
    }
}
