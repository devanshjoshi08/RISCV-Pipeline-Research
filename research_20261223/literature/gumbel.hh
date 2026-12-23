// Cost model only. No execution or certification logic for generating tokens.
// Scores are unscaled logits. The draw adds T times independent unit Gumbels.
#pragma once
#include <algorithm>
#include <cassert>
#include <cmath>
#include <numeric>
#include <vector>

namespace gumbel {
using Vec = std::vector<double>;
struct Touch {
    Vec exact; // incumbent's block is acquired
    Vec tail;  // incumbent bypasses the refinement tail, neighbours may need it
};
struct Range {
    Touch lo, hi;
    Vec oracle;
};
struct Race {
    int n;
    Vec p, shift;
    double T;
    Vec a, z;
    Race(Vec approx, Vec ref, double temperature)
        : n(approx.size()), p(n), shift(n), T(temperature), a(approx), z(ref) {
        assert(n > 0 && n == int(z.size()) && T > 0);
        const double mx = *std::max_element(a.begin(),a.end());
        double sum = 0;
        for (int i=0; i<n; ++i) {
            p[i] = std::exp((a[i]-mx)/T);
            sum += p[i];
            shift[i] = (a[i]-z[i])/T;
        }
        for (auto &v:p) v /= sum;
    }
    Vec scales(const Vec &target) const {
        assert(n == int(target.size()));
        Vec b(n);
        for (int i=0; i<n; ++i) {
            b[i] = std::exp((target[i]-a[i])/T);
            assert(std::isfinite(b[i]) && b[i]>0);
        }
        return b;
    }
    // Marginal probability that some target_i + T G_i strictly exceeds
    // z_j + T G_j where j maximizes a + T G. Requires target_i <= z_i.
    double beat(const Vec &target) const {
        const Vec b = scales(target);
        std::vector<int> ib(n), js(n);
        std::iota(ib.begin(),ib.end(),0);
        js=ib;
        std::sort(ib.begin(),ib.end(),[&](int i,int j){return b[i]>b[j];});
        std::sort(js.begin(),js.end(),[&](int i,int j){return shift[i]<shift[j];});
        double mass=0, scaled=0, outcome=0;
        int k=0;
        for (const int j:js) {
            assert(target[j] <= z[j]);
            const double t=std::exp(shift[j]);
            while (k<n && b[ib[k]]*t>1) {
                const int i=ib[k++];
                mass+=p[i]; scaled+=p[i]*b[i];
            }
            double d=std::max(0.,scaled*t-mass);
            outcome+=p[j]*(d/(1+d));
        }
        return outcome;
    }
    // Width zero integrates exactly over all incumbents. Positive widths bin
    // log ratios and bracket the expectation by monotonicity. For a cascade,
    // use min(u4,u8) as the exact-fetch upper, and u4 for the tail.
    Range grouped(const Vec &upper, int block, double width=0.) const {
        assert(block>0 && width>=0);
        const Vec b = scales(upper);
        const int m=(n+block-1)/block;
        Touch init{Vec(m),Vec(m)};
        Range out{init,init,Vec(m)};
        Vec weights(m), ups(m), d0(m), d1(m), within(m);
        const double mz=*std::max_element(z.begin(),z.end());
        double total=0;
        for (int i=0;i<n;++i) {
            assert(upper[i] >= z[i]);
            weights[i/block]+=std::exp((z[i]-mz)/T);
            ups[i/block]+=std::exp((upper[i]-mz)/T);
        }
        for (double v:weights) total+=v;
        for (int h=0;h<m;++h)
            out.oracle[h]=ups[h]/(ups[h]+(total-weights[h]));
        auto rate=[&](int i,double x){return p[i]*std::max(0.,b[i]*x-1);};
        auto prob=[](double d){assert(std::isfinite(d));return d/(1+d);};
        std::vector<int> order(n);
        std::iota(order.begin(),order.end(),0);
        std::sort(order.begin(),order.end(),[&](int i,int j){return shift[i]<shift[j];});
        for (int l=0;l<n;) {
            int r=l+1;
            while (r<n && shift[order[r]]-shift[order[l]]<=width) ++r;
            const double x0=std::exp(shift[order[l]]),x1=std::exp(shift[order[r-1]]);
            double mass=0;
            std::fill(within.begin(),within.end(),0.);
            std::fill(d0.begin(),d0.end(),0.);
            std::fill(d1.begin(),d1.end(),0.);
            for (int k=l;k<r;++k) {
                int j=order[k],h=j/block;
                double x=std::exp(shift[j]),d=0;
                mass+=p[j]; within[h]+=p[j];
                for (int i=h*block;i<std::min((h+1)*block,n);++i)
                    if (i!=j) d+=rate(i,x);
                out.lo.tail[h]+=p[j]*prob(d);
                out.hi.tail[h]+=p[j]*prob(d);
            }
            for (int i=0;i<n;++i) {
                d0[i/block]+=rate(i,x0);
                d1[i/block]+=rate(i,x1);
            }
            for (int h=0;h<m;++h) {
                const double outside=mass-within[h];
                double lprob=outside*prob(d0[h]),hprob=outside*prob(d1[h]);
                out.lo.exact[h]+=lprob+within[h];
                out.hi.exact[h]+=hprob+within[h];
                out.lo.tail[h]+=lprob;
                out.hi.tail[h]+=hprob;
            }
            l=r;
        }
        return out;
    }
};
} // namespace gumbel
