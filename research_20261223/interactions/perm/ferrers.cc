#include <cmath>
#include <cstdint>
#include <algorithm>
#include <random>
#include <numeric>
#include <cassert>
#include <array>
using namespace std;
using U=uint64_t;
constexpr int N=16;
struct Counts{
    U p[N]{},q[N]{},same[N]{},pcert=0,qcert=0;
};
// Keep key k at i. Count permutations assigning every j!=i another key
// strictly above max(a*w[j], b*v[j]). Eligibility sets are nested.
static U ways(const double* e,int n,int i,int k,double a,const double*w,double b,const double*v){
    int hist[N]{};
    for(int j=0;j<n;j++)if(j!=i){
        double x=max(a*w[j],b*v[j]);
        int r=n-(upper_bound(e,e+n,x)-e)-(e[k]>x);
        if(!r)return 0;
        hist[r]++;
    }
    U ans=1;int used=0;
    for(int r=1;r<n;r++){
        if(used+hist[r]>r)return 0;
        for(int l=0;l<hist[r];l++){ans*=r-used;used++;}
    }
    return ans;
}
static Counts count_keys(const double*e,int n,double cutoff,const double*w,const double*v){
    Counts ct;
    for(int i=0;i<n;i++)for(int k=0;k<n;k++){
        double a=e[k]/w[i],b=e[k]/v[i];
        if(a<=cutoff){
            U c=ways(e,n,i,k,a,w,0.,v);ct.pcert+=c;
            if(b>cutoff&&c){U d=ways(e,n,i,k,a,w,cutoff,v);assert(d<=c);c-=d;}
            ct.p[i]+=c;
        }
        if(b<=cutoff){
            U c=ways(e,n,i,k,0.,w,b,v);ct.qcert+=c;
            if(a>cutoff&&c){U d=ways(e,n,i,k,cutoff,w,b,v);assert(d<=c);c-=d;}
            ct.q[i]+=c;
        }
        if(a<=cutoff&&b<=cutoff)ct.same[i]+=ways(e,n,i,k,a,w,b,v);
    }
    return ct;
}
extern "C" void check_counts(const double*e,int n,double cutoff,const double*w,const double*v,U*out){
    auto c=count_keys(e,n,cutoff,w,v);
    for(int j=0;j<n;j++){out[j]=c.p[j];out[n+j]=c.q[j];out[n*2+j]=c.same[j];}
    out[n*3]=c.pcert;out[n*3+1]=c.qcert;
}
extern "C" void estimate_keys(const double*weights,const double*draft,const double*overlap,int m,int n,int trials,U seed,double*out){
    assert(n<=N&&n>=1&&m>=n);
    mt19937_64 rng(seed);
    int idx[512];assert(m<=512);iota(idx,idx+m,0);
    U f=1;for(int j=1;j<=n;j++)f*=j;
    for(int r=0;r<trials;r++){
        double w[N],v[N],e[N],o[N],x=0.;
        for(int j=0;j<n;j++){
            x-=log(((rng()>>12)+.5)*0x1p-52)/(m-j);
            e[j]=x;
            swap(idx[j],idx[uniform_int_distribution<int>(j,m-1)(rng)]);
            w[j]=weights[idx[j]];v[j]=draft[idx[j]];o[j]=overlap[idx[j]];
        }
        double t=m==n?INFINITY:x-log(((rng()>>12)+.5)*0x1p-52)/(m-n);
        auto c=count_keys(e,n,t,w,v);
        U a=0,b=0,s=0;double inc=0,si=0;
        for(int i=0;i<n;i++){
            a+=c.p[i];b+=c.q[i];s+=c.same[i];
            auto both=min(c.p[i],c.q[i]);assert(c.same[i]<=both);
            inc+=(both-c.same[i])*o[i];si+=both-c.same[i];
        }
        assert(a==b&&a<=c.pcert&&b<=c.qcert&&c.pcert<=f&&c.qcert<=f);
        out[0]+=double(c.pcert)/f;out[1]+=double(c.qcert)/f;out[2]+=double(a)/f;
        out[3]+=double(s)/f;out[4]+=inc/f;out[5]+=si/f;out[6]+=(inc/f)*(inc/f);
    }
    for(int l=0;l<7;l++)out[l]/=trials;
}
