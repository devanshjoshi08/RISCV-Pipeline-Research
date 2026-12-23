#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <vector>
#include <fstream>
#include <cstdint>
using namespace std;
struct R{unsigned n;uint8_t y,p,conf,bank;int16_t sum;uint8_t tage,alt;unsigned rnd;};
static_assert(sizeof(R)==16);
vector<R> load(string p){
    ifstream f(p,ios::binary|ios::ate);assert(f);size_t n=f.tellg();
    assert(n&&n%sizeof(R)==0);vector<R>v(n/sizeof(R));
    f.seekg(0);f.read((char*)v.data(),n);assert(f);return v;
}
int main(int argc,char**argv){
    string mode=argv[1];
    if(mode=="pair"){
        assert(argc==5);auto x=load(argv[2]),y=load(argv[3]);unsigned start=stoul(argv[4]);
        assert(x.size()==y.size());
        long n=0,m=0,b=0,hd=0,bank=0,sc=0,tage=0,rng=0,hconf=0,first=-1,last=-1,fr=-1,diff0=0;
        long d[6]{},sum[6]{};
        for(size_t i=0;i<x.size();++i){
            auto a=x[i],c=y[i];
            assert(a.n==c.n&&a.y==c.y);
            if(a.n<start){assert(a.p==c.p&&a.bank==c.bank&&a.sum==c.sum&&a.rnd==c.rnd);continue;}
            bool diff=a.p!=c.p;int t=a.n-start;
            int j=(t>=256)+(t>=4096)+(t>=65536)+(t>=262144)+(t>=1048576);
            d[j]+=diff;sum[j]++;
            n++;m+=a.p!=a.y;b+=c.p!=c.y;hd+=diff;bank+=a.bank!=c.bank;sc+=a.sum!=c.sum;tage+=a.tage!=c.tage;
            rng+=a.rnd!=c.rnd;hconf+=diff&&a.conf==2;diff0+=t==0&&diff;
            if(diff)first=first<0?t:first,last=t;
            if(a.rnd!=c.rnd&&fr<0)fr=t;
        }
        for(long a:{n,m,b,hd,bank,sc,tage,rng,hconf,first,last,fr,diff0})cout<<a<<',';
        for(int j=0;j<6;j++)cout<<d[j]<<','<<sum[j]<<(j==5?'\n':',');
    }else if(mode=="votes"){
        assert(argc==11);
        vector<vector<R>> v;
        for(int j=2;j<argc;j++)v.push_back(load(argv[j]));
        long h[10]{},base[9]{},vote3=0,vote5=0,vote7=0,weighted=0,conf=0;
        for(auto&x:v)assert(x.size()==v[0].size());
        for(size_t i=0;i<v[0].size();i++){
            auto a=v[0][i];int n=0,w=0;
            for(int j=0;j<9;j++){
                auto c=v[j][i];assert(c.n==a.n&&c.y==a.y);
                int err=c.p!=a.y;
                n+=err;base[j]+=err;
                w+=(err?1:-1)*(1+c.conf);
                if(j==2)vote3+=n>=2;
                if(j==4)vote5+=n>=3;
                if(j==6)vote7+=n>=4;
            }
            ++h[n];weighted+=(w>0||(w==0&&n>=5));conf+=a.conf==2&&n&&n<9;
        }
        long vote9=0;for(int j=5;j<=9;j++)vote9+=h[j];
        cout<<v[0].size()<<','<<vote3<<','<<vote5<<','<<vote7<<','<<vote9<<','<<weighted<<','<<conf;
        for(auto q:base)cout<<','<<q;for(auto q:h)cout<<','<<q;cout<<'\n';
    }else return 1;
}
