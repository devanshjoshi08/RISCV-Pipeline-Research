// Conditional product and block verification. All ratios are log(P/Q).
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <random>
#include <vector>
namespace pc {
#if defined(PC_HEADS) && defined(PC_VOCAB)
constexpr int B=PC_HEADS,V=PC_VOCAB,M=32;
#else
constexpr int B=8,V=2048,M=32;
#endif
static_assert(B>0 && B<=32 && V>=2);
struct RNG{
    std::mt19937_64 state;
    explicit RNG(uint64_t seed):state(seed){}
    double operator()(){return ((state()>>12)+.5)*0x1p-52;}
};
struct Count{
    unsigned target=0,residual=0,retries=0,visited=0;
};
struct Head{
    using Vec=std::array<double,V>;
    Vec p,q,cdf,plus;
    int x;
    double logratio;
    static double normalize(Vec&v,const float *s){
        double top=*std::max_element(s,s+V);
        double z=0;
        for(int i=0;i<V;i++)z+=(v[i]=std::exp(double(s[i])-top));
        for(auto &x:v)x/=z;
        return z;
    }
    void setup(const float *a,const float *b,int token){
        normalize(p,a);normalize(q,b);
        x=token;assert(x>=0&&x<V&&q[x]>0);
        logratio=std::log(p[x]/q[x]);
        double c=0,u=0;
        for(int i=0;i<V;i++){cdf[i]=(c+=p[i]);plus[i]=(u+=std::max(0.,p[i]-q[i]));}
        assert(std::abs(c-1)<1e-10);
    }
    template<bool prior>int sample(bool excess,RNG&r,Count&c)const{
        c.residual+=excess;c.target+=!excess;
        const auto&v=excess?plus:cdf;
        if constexpr(prior){
            assert(v.back()>0.);
            auto k=std::upper_bound(v.begin(),v.end(),r()*v.back());
            assert(k!=v.end());return int(k-v.begin());
        }else{
            double sum=1;
            if(excess){
                sum=0;
                for(int j=0;j<V;j++)sum+=std::max(0.,p[j]-q[j]);
            }
            double h=r()*sum;int last=-1;
            for(int j=0;j<V;j++){
                double a=excess?std::max(0.,p[j]-q[j]):p[j];
                if(a>0)last=j;
                if((h-=a)<0)return j;
            }
            assert(last>=0);
            return last;
        }
    }
};
using Tokens=std::array<int,B>;
struct Row{
    std::array<Head,B> heads;
    std::array<double,2*B> ell;
    Tokens x;
    void finish(){
        for(int i=0;i<B;i++){ell[B+i]=heads[i].logratio;x[i]=heads[i].x;}
        for(int i=B-1;i>0;i--)ell[i]=ell[2*i]+ell[2*i+1];
    }
};
struct Choice{double ratio;unsigned mask;};
struct Result{
    int accepted;
    Tokens y;
    Count c;
};
inline double surplus_log(double p,double q){
    assert(p>0.);
    return q>0?std::log(p/q):INFINITY;
}
inline double mass(double logRatio){return -std::expm1(logRatio);}
inline double keep(double surplus,double other){
    // max(0,1-exp(-surplus-other))/(1-exp(-surplus)).
    // On a one-child route, stop without making the other child change.
    if(other==-INFINITY)return 0.;
    return surplus+other<=0?0:mass(-surplus-other)/mass(-surplus);
}
template<bool prior,bool eager,int j=1>
inline Choice correct(const Row &v,Tokens&temp,RNG&r,Count&c){
    if constexpr(j>=B){
        int k=j-B;
        const auto &h=v.heads[k];
        int y=h.sample<prior>(true,r,c);temp[k]=y;
        return {surplus_log(h.p[y],h.q[y]),1u<<k};
    }else{
        constexpr int A=j*2,C=A+1;
        double a=v.ell[A],b=v.ell[C];
        if(a>=0){
            auto t=correct<prior,eager,C>(v,temp,r,c);
            return {a+t.ratio,t.mask};
        }
        if(b>=0){
            auto t=correct<prior,eager,A>(v,temp,r,c);
            return {b+t.ratio,t.mask};
        }
        // Conditional nonempty mask of changes from the independent children.
        double w=r()*mass(a+b);
        double qa=mass(a)*std::exp(b),qb=mass(b)*std::exp(a);
        int first=w<qa?1:w<qa+qb?2:3;
        double u=r();
        Choice left{},right{};
        if(eager||first!=2)left=correct<prior,eager,A>(v,temp,r,c);
        if(eager||first!=1)right=correct<prior,eager,C>(v,temp,r,c);
        if(first==1&&u<keep(left.ratio,b))return {left.ratio+b,left.mask};
        if(first==2&&u<keep(right.ratio,a))return {right.ratio+a,right.mask};
        if constexpr(!eager){
            if(first==1)right=correct<prior,eager,C>(v,temp,r,c);
            if(first==2)left=correct<prior,eager,A>(v,temp,r,c);
        }
        return {left.ratio+right.ratio,left.mask|right.mask};
    }
}
enum Method{HEADS,JOINT,GLOBAL,BLOCK,EAGER,STOP,NM};
inline const char* labels[]={"heads","joint","global","block","eager","stop"};
template<bool prior,Method mode>
Result verify(const Row*rows,int k,RNG&r){
    Count c;std::array<double,M+1> carry{};
    if constexpr(mode==BLOCK||mode==EAGER||mode==STOP){
        for(int t=0;t<k;t++)carry[t+1]=std::min(0.,carry[t]+rows[t].ell[1]);
        if(r()<std::exp(carry[k]))return {k,{},c};
    }
    for(int step=0;step<k;step++){
        int t=(mode==HEADS||mode==JOINT||mode==GLOBAL)?step:k-1-step;
        const Row &v=rows[t];
        double g=v.ell[1];
        ++c.visited;
        Tokens y=v.x;
        if constexpr(mode==HEADS){
            for(int j=0;j<B;j++)if(r()>=std::exp(v.ell[j+B]))y[j]=v.heads[j].sample<prior>(true,r,c);
            if(y!=v.x)return {t,y,c};
            continue;
        }
        if constexpr(mode==JOINT||mode==GLOBAL)if(r()<std::exp(g))continue;
        double z=carry[t];
        if constexpr(mode==GLOBAL||mode==STOP){
            assert(g+z<0);
            while(true){
                ++c.retries;
                if(r()>=std::exp(z))break;
                double ratio=z;
                for(int j=0;j<B;j++){
                    auto&h=v.heads[j];int a=h.sample<prior>(false,r,c);y[j]=a;
                    ratio+=surplus_log(h.p[a],h.q[a]);
                }
                if(ratio>0&&r()>=std::exp(-ratio))return {t,y,c};
            }
            continue;
        }
        assert(z+g<0);
        if(g>=0||r()*mass(z+g)>=std::exp(z)*mass(g))continue;
        Tokens scratch{};
        Choice fix=correct<prior,mode==EAGER>(v,scratch,r,c);
        assert(fix.ratio>0);
        if(r()>=keep(fix.ratio,z))continue;
        for(int j=0;j<B;j++)if((fix.mask>>j)&1)y[j]=scratch[j];
        return {t,y,c};
    }
    assert(mode==HEADS||mode==JOINT||mode==GLOBAL);
    return {k,{},c};
}
} // namespace pc
