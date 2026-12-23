#pragma once
#ifndef SWEEP_CUSTOM_MODEL
#include "model.hh"
#endif
namespace sweep{
using Dist=array<double,H*V>;
using pc::RNG;
enum Op{Heads,Joint,Tree,Fresh,Shared,Block,Keep};
struct Policy{const char*name;Op verify,rest;};
constexpr Policy policies[]={
    {"joint-fresh",Joint,Fresh},{"tree-fresh",Tree,Fresh},{"heads-heads",Heads,Heads},
    {"joint-heads",Joint,Heads},{"joint-shared",Joint,Shared},{"tree-heads",Tree,Heads},
    {"tree-shared",Tree,Shared},{"tree-tree",Tree,Tree},{"block-fresh",Block,Fresh},
    {"block-keep",Keep,Keep},{"joint-joint",Joint,Joint},{"heads-shared",Heads,Shared}};
struct Slot{Dist q;Tokens x;};
inline void probs(const float*y,Dist&out,int top){
    for(int h=0;h<H;h++){
        auto s=y+h*V;auto d=out.data()+h*V;
        float m=*max_element(s,s+V),c=-INFINITY;
        if(top){
            array<float,V>v;copy_n(s,V,v.begin());
            nth_element(v.begin(),v.begin()+V-top,v.end());c=v[V-top];
        }
        double den=0;
        for(int i=0;i<V;i++)den+=(d[i]=s[i]>=c?exp(double(s[i])-m):0.);
        for(int i=0;i<V;i++)d[i]/=den;
    }
}
inline Tokens draw(const Dist&p,RNG&r,Op kind,uint64_t seed){
    Tokens out{};
    RNG common(seed);
    for(int i=0;i<H;i++){
        auto v=p.data()+i*V;
        int best=-1;
        if(kind==Shared){
            double winner=-INFINITY;
            for(int j=0;j<V;j++){
                // Equivalent to adding the same Gumbel to each log probability.
                double u=v[j]/(-log(common()));
                if(u>winner){best=j;winner=u;}
            }
        }else{
            double u=r();
            for(int j=0;j<V;j++)if(v[j]>0){best=j;if((u-=v[j])<0.)break;}
        }
        assert(best>=0&&v[best]>0);
        out[i]=best;
    }
    return out;
}
inline void prep(pc::Row&r,const Slot&s,const Dist&p){
    for(int h=0;h<H;h++){
        auto&v=r.heads[h];v.x=s.x[h];
        const double*pd=p.data()+h*V,*qd=s.q.data()+h*V;
        copy_n(pd,V,v.p.begin());copy_n(qd,V,v.q.begin());
        assert(qd[v.x]>0);v.logratio=pd[v.x]>0?log(pd[v.x]/qd[v.x]):-INFINITY;
        double c=0,d=0;
        for(int i=0;i<V;i++){
            v.cdf[i]=(c+=pd[i]);v.plus[i]=(d+=max(0.,pd[i]-qd[i]));
        }
    }
    r.finish();
}
inline Tokens mismatch(const pc::Row&r,RNG&random){
    Tokens out=r.x,tmp{};pc::Count count;
    auto ans=pc::correct<true,false>(r,tmp,random,count);
    assert(ans.ratio>0.);
    for(int j=0;j<H;j++)if(ans.mask&(1u<<j))out[j]=tmp[j];
    assert(out!=r.x);return out;
}
inline Tokens step(Op op,const pc::Row&r,RNG&random){
    pc::Result ans;
    if(op==Heads)ans=pc::verify<true,pc::HEADS>(&r,1,random);
    else if(op==Joint)ans=pc::verify<true,pc::GLOBAL>(&r,1,random);
    else {assert(op==Tree);ans=pc::verify<true,pc::JOINT>(&r,1,random);}
    return ans.accepted?r.x:ans.y;
}
inline int backward(const pc::Row*rows,Tokens*output,int n,RNG&coin){
    // On a reached off-diagonal use one unscaled mismatch if needed.
    // Retain the original token or the new partner for every skipped row.
    double z[pc::M+1]{};
    for(int i=0;i<n;i++)z[i+1]=min(0.,z[i]+rows[i].ell[1]);
    if(coin()<exp(z[n]))return n;
    for(int i=n-1;i>=0;i--){
        const auto&v=rows[i];double g=v.ell[1];
        assert(z[i+1]<0);
        if(g>=0||coin()*pc::mass(z[i+1])>=pc::mass(g))continue;
        auto y=mismatch(v,coin);output[i]=y;
        if(z[i]==-INFINITY)continue;
        double rho=0;
        for(int h=0;h<H;h++){
            auto&t=v.heads[h];
            rho+=pc::surplus_log(t.p[y[h]],t.q[y[h]]);
        }
        assert(rho>0);
        if(rho+z[i]>0&&coin()*pc::mass(-rho)<exp(z[i])*pc::mass(-rho-z[i]))return i;
    }
    assert(false);return -1;
}
inline int changes(Tokens x,Tokens y){int n=0;for(int j=0;j<H;j++)n+=x[j]!=y[j];return n;}
} // namespace sweep
