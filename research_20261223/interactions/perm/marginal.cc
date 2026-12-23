#include <algorithm>
#include <bit>
#include <cassert>
#include <cmath>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using U=unsigned;
struct Dist {
    double s=0;
    vector<double> hit,miss;
};
static Dist compute_dist(const double*w,int m,const int*x,int R,double W){
    Dist d;d.hit.resize(m);d.miss.resize(m);
    assert(R>=1&&R<=m&&R<=16&&W>0);
    if(R==m){
        d.s=1;
        for(int i=0;i<m;i++)d.hit[i]=w[i]/W;
        return d;
    }
    // DP over all visited labels, integrating repeated rejections of known labels exactly.
    const U full=(1u<<R)-1;
    double total=0,failure=0;
    double off[16]{};
    vector<double> F(full+1),den(full+1);
    F[0]=1;den[0]=m;
    for(U a=0;a<=full;a++){
        if(a){int i=countr_zero(a);den[a]=den[a&(a-1)]-1+w[x[i]];}
        double reach=F[a]/den[a];
        if(reach==0)continue;
        total+=reach;
        int k=popcount(a);
        if(a==full){failure=reach*(m-k);continue;}
        double next=reach*(m-k)/(R-k);
        for(U b=full^a;b;b&=b-1){
            int i=countr_zero(b);U c=a|(1u<<i);
            off[i]+=next-reach;
            F[c]+=next*(1-w[x[i]]);
        }
    }
    double tail=W;
    for(int i=0;i<R;i++){
        int j=x[i];tail-=w[j];
        d.hit[j]=w[j]*(total+off[i]);
        d.s+=d.hit[j];
    }
    assert(abs(d.s+failure-1.)<1.e-10);
    for(int i=0;i<m;i++)d.miss[i]=w[i]*((1.-tail/(m-R))/W+1./(m-R));
    for(int i=0;i<R;i++){
        int j=x[i];d.miss[j]-=w[j]/(m-R);
        if(d.s>0)d.hit[j]/=d.s;
    }
    return d;
}
extern "C" void check_dp(const double*w,int m,const int*x,int R,double*out){
    auto d=compute_dist(w,m,x,R,accumulate(w,w+m,0.));
    out[0]=d.s;copy(d.hit.begin(),d.hit.end(),out+1);copy(d.miss.begin(),d.miss.end(),out+1+m);
}
extern "C" void estimate_dp(const double*w,const double*v,const double*o,int m,int R,int trials,uint64_t seed,double*out){
    mt19937_64 gen(seed);
    vector<int> x(m);iota(x.begin(),x.end(),0);
    double W=accumulate(w,w+m,0.),V=accumulate(v,v+m,0.);
    double dense=0;for(int i=0;i<m;i++)dense+=o[i]*min(w[i]/W,v[i]/V);
    for(int t=0;t<trials;t++){
        for(int j=0;j<R;j++)swap(x[j],x[uniform_int_distribution<int>(j,m-1)(gen)]);
        auto a=compute_dist(w,m,x.data(),R,W),b=compute_dist(v,m,x.data(),R,V);
        double val=0,same=0;
        for(int i=0;i<m;i++){
            double r=min(a.s,b.s)*min(a.hit[i],b.hit[i])+(1-max(a.s,b.s))*min(a.miss[i],b.miss[i]);
            if(a.s>b.s)r+=(a.s-b.s)*min(a.hit[i],b.miss[i]);
            if(b.s>a.s)r+=(b.s-a.s)*min(a.miss[i],b.hit[i]);
            val+=r*o[i];same+=r;
        }
        out[0]+=a.s;out[1]+=b.s;out[2]+=min(a.s,b.s);
        out[3]+=same;out[4]+=val;out[5]+=dense;out[6]+=val*val;
    }
    for(int i=0;i<7;i++)out[i]/=trials;
}
// Acceleration for offline evaluation only. One sorted per-token likelihood ratio CDF per context row.
struct Overlap {
    int V;
    const double *data;
    double operator()(int i,double a,double b)const{
        if(a<=0||b<=0)return 0.;
        const double *curve=data+i*3*V;
        auto k=upper_bound(curve,curve+V,b/a)-curve;
        if(k==0)return b*curve[3*V-1];
        return a*curve[V+k-1]+b*(curve[3*V-1]-curve[2*V+k-1]);
    }
};
extern "C" void estimate_joint(const double*w,const double*v,const double*curve,int Vocab,int m,int R,int trials,uint64_t seed,double*out){
    mt19937_64 gen(seed);
    vector<int> x(m);iota(x.begin(),x.end(),0);
    double W=accumulate(w,w+m,0.),V=accumulate(v,v+m,0.);
    Overlap val{Vocab,curve};
    double dense=0;for(int i=0;i<m;i++)dense+=val(i,w[i]/W,v[i]/V);
    for(int t=0;t<trials;t++){
        for(int j=0;j<R;j++)swap(x[j],x[uniform_int_distribution<int>(j,m-1)(gen)]);
        auto a=compute_dist(w,m,x.data(),R,W),b=compute_dist(v,m,x.data(),R,V);
        double score=0,old=0,upper=0;
        for(int i=0;i<m;i++){
            auto add=[&](double r,double c,double d){
                if(r<=0||c<=0||d<=0)return;
                score+=r*val(i,c,d);
                old+=r*min(c,d)*val(i,1.,1.);
            };
            add(min(a.s,b.s),a.hit[i],b.hit[i]);
            add(1-max(a.s,b.s),a.miss[i],b.miss[i]);
            if(a.s>b.s)add(a.s-b.s,a.hit[i],b.miss[i]);
            if(b.s>a.s)add(b.s-a.s,a.miss[i],b.hit[i]);
            upper+=val(i,a.s*a.hit[i]+(1-a.s)*a.miss[i],b.s*b.hit[i]+(1-b.s)*b.miss[i]);
        }
        assert(old<=score+1.e-8&&score<=upper+1.e-8);
        out[0]+=a.s;out[1]+=b.s;out[2]+=min(a.s,b.s);
        out[3]+=old;out[4]+=score;out[5]+=score*score;out[6]+=upper;out[7]+=dense;
    }
    for(int i=0;i<8;i++)out[i]/=trials;
}
