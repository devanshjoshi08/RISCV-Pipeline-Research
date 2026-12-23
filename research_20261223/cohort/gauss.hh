#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cassert>
#include <cstdint>
#include <random>
namespace cg {
constexpr int MAX_K=64;
constexpr double inf=__builtin_huge_val();
struct Random {
    std::mt19937_64 engine;
    std::normal_distribution<double> stdn;
    explicit Random(uint64_t seed):engine(seed){}
    double u(){return (double(engine()>>12)+.5)*0x1p-52;}
    double n(){return stdn(engine);}
};
struct Step{
    double noise;    // Q-standardized proposal, oriented toward target P
    double d;        // nonnegative norm of mean separation in units of sigma
    double ratio;    // log P/Q
    double carry;    // preceding log z
    Step()=default;
    Step(double t,double distance,double z):noise(t),d(distance),ratio(d*(t-d*.5)),carry(z){}
    double next()const{return std::min(0.,carry+ratio);}
    double gate()const{
        if(ratio>=carry)return 0;
        if(carry==0)return 1;
        return std::exp(carry)*(-std::expm1(ratio-carry))/(-std::expm1(carry+ratio));
    }
    static double upper(double t){return .5*std::erfc(t*0.70710678118654752440);}
    double limit()const{assert(d>0);return -carry/d-.5*d;}
    double tail(double t)const{return std::max(0.,std::exp(carry)*upper(t)-upper(t+d));}
    double mass()const{return d>0?tail(limit()):0;}
    double invert(double u,int it=36)const{
        double a=limit(),b=std::max(14.,a+9.);
        double th=u*mass();
        assert(th>0.);
        for(int i=0;i<it;i++){
            double mid=.5*(a+b);
            if(tail(mid)>th)a=mid;else b=mid;
        }
        return .5*(a+b);
    }
};
using Path=std::array<Step,MAX_K>;
struct Answer{
    int accept;       // accepted positions before correction
    double z;         // corrective standardized draw under P
    int scanned,draws;
};
enum Mode{GATE,CDF,REJECT,TOKEN,MODECOUNT};
inline const char *label[]={"gate","cdf","reject","step"};
inline Answer select(const Path &a,int K,Random&r,Mode m,int it=36){
    int scan=0,samples=0;
    if(m==TOKEN){
        for(int j=0;j<K;j++)if(a[j].ratio<0&&r.u()>=std::exp(a[j].ratio))return {j,-a[j].noise,j+1,0};
        return {K,0.,K,0};
    }
    if(r.u()<std::exp(a[K-1].next()))return {K,0.,0,0};
    for(int j=K-1;j>=0;j--){
        const Step &v=a[j];
        ++scan;
        // This statement is mathematically required only by the conditional
        // mismatch kernels. For ordinary BV a backward coin can reach z_j=1
        // only with zero probability, since the previous prefix then passes.
        assert(v.next()<0);
        if(m==GATE){
            if(r.u()<v.gate())return {j,-v.noise,scan,samples};
        }else if(m==CDF){
            double mass=v.mass(),miss=-std::expm1(v.carry);
            assert(mass+miss>0);
            if(r.u()*(mass+miss)<mass)return {j,v.invert(r.u(),it),scan,1};
        }else{
            // Strong shortcut. At z=1 the unscaled reflection is exact.
            if(v.carry==0)return {j,-v.noise,scan,samples};
            if(v.d==0)continue;
            // Do not skip when r>=1 for the independent STOP mixture!
            // Its decision is conditional only on the prefix.
            bool stop=false;
            while(!stop){
                ++samples;
                if(r.u()>=std::exp(v.carry)){stop=true;continue;}
                double y=r.n();
                double logt=-v.d*(y+.5*v.d)-v.carry;
                if(logt<0&&r.u()>=std::exp(logt))return {j,y,scan,samples};
            }
        }
    }
    assert(false);return {-1,0,0,0};
}
} // namespace cg
