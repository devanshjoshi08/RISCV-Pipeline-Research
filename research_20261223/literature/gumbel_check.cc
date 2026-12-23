// Independent shared-noise experiments. Compare deterministic probabilities
// to the direct max of perturbed scores, with no use of race clocks.
#include "gumbel.hh"
#include <iostream>
#include <random>
#include <string>
using namespace gumbel;
static std::mt19937_64 gen(20261223);
struct Case {
    Vec a,z,u,l;
    double T;
};
static Vec pmiss(const Vec &x,const Vec &y) {
    Vec q(x.size());
    for (int i=0;i<int(q.size());i++)q[i]=1-(1-x[i])*(1-y[i]);
    return q;
}
int main(){
    constexpr int n=7, reps=250000;
    int count=0;
    double max_z=0,max_abs=0;
    std::cout<<"case,temperature,block,draws,checks,max_abs,max_z\n";
    for(int mode:{0,1,2,3}) for(double t:{.4,1.,2.}) for(int k:{1,3,7}){
        const int m=(n+k-1)/k;
        std::vector<Case> cases;
        Vec p(m),tail(m),oracle(m);
        double flip=0,tighten=0;
        for(int b:{0,1}){
            Vec a(n),z(n),u(n),l(n);
            std::uniform_real_distribution<double> draw(-1.,1.);
            for(int i=0;i<n;i++){
                a[i]=mode==1?0.:draw(gen)*3;
                z[i]=mode==0?a[i]:a[i]+draw(gen);
                double r=std::abs(a[i]-z[i])+.2+std::abs(draw(gen));
                u[i]=mode==2?z[i]+.01:a[i]+r;  // allows u below a
                l[i]=mode==3?z[i]-.04:a[i]-r;  // allows l above a
            }
            Race r(a,z,t);
            Range ex=r.grouped(u,k),br=r.grouped(u,k,.15);
            for(int h=0;h<m;h++){
                assert(br.lo.exact[h]<=ex.lo.exact[h]+1e-12);
                assert(br.hi.exact[h]>=ex.lo.exact[h]-1e-12);
                assert(br.lo.tail[h]<=ex.lo.tail[h]+1e-12);
                assert(br.hi.tail[h]>=ex.lo.tail[h]-1e-12);
            }
            p=pmiss(p,ex.lo.exact);
            tail=pmiss(tail,ex.lo.tail);
            oracle=pmiss(oracle,ex.oracle);
            if(!b){flip=r.beat(z);tighten=r.beat(l);}
            cases.push_back({a,z,u,l,t});
        }
        Vec emp(m),sub(m),opt(m);
        double loss=0,cap=0;
        for(int rep=0;rep<reps;rep++){
            unsigned blocks=0,tails=0,ideal=0;
            for(int b:{0,1}){
                auto &c=cases[b];
                double g[n],best=-INFINITY,low=-INFINITY,pre=-INFINITY;
                int j=-1;
                for(int i=0;i<n;i++){
                    double u=std::ldexp(double(gen()>>12)+.5,-52);
                    g[i]=-t*std::log(-std::log(u));
                    best=std::max(best,c.z[i]+g[i]);
                    low=std::max(low,c.l[i]+g[i]);
                    if(c.a[i]+g[i]>pre){j=i;pre=c.a[i]+g[i];}
                }
                double inc=c.z[j]+g[j];
                if(!b){loss+=best>inc;cap+=low>inc;}
                for(int i=0;i<n;i++){
                    unsigned mask=1u<<(i/k);
                    if(c.u[i]+g[i]>=inc){
                        blocks|=mask;
                        if(i!=j)tails|=mask;
                    }
                    if(c.u[i]+g[i]>=best)ideal|=mask;
                }
            }
            for(int h=0;h<m;h++){
                emp[h]+=(blocks>>h)&1;
                sub[h]+=(tails>>h)&1;
                opt[h]+=(ideal>>h)&1;
            }
        }
        double worst=0,diff=0;
        auto test=[&](double pred,double seen){
            double err=std::abs(pred-seen/reps);
            double sd=std::sqrt(std::max(1.,reps*pred*(1.-pred)))/reps;
            worst=std::max(worst,err/sd);diff=std::max(diff,err);count++;
            assert(err<6*sd);
        };
        test(flip,loss);test(tighten,cap);
        for(int h=0;h<m;h++){
            test(p[h],emp[h]);test(tail[h],sub[h]);test(oracle[h],opt[h]);
        }
        std::cout<<mode<<','<<t<<','<<k<<','<<reps<<','<<3*m+2<<','<<diff<<','<<worst<<'\n';
        max_abs=std::max(max_abs,diff);max_z=std::max(max_z,worst);
    }
    std::cerr<<"checks="<<count<<" max_abs="<<max_abs<<" max_z="<<max_z<<'\n';
}
