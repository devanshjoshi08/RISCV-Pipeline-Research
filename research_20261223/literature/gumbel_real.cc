// Build from literature/, execute from ../frontier/select with cached inputs.
// Uses the existing quantization code. Only the probability check is independent.
#include "../frontier/select/cert.hh"
#include "gumbel.hh"
#include <iomanip>
int main(){
    Eval e;
    Filter f(e,0,16,64,4,true);
    mt19937_64 rng(1232026);
    constexpr int samples=512, block=16;
    auto sum=[](const gumbel::Vec& v){return accumulate(v.begin(),v.end(),0.);};
    cout<<setprecision(9);
    cout<<"pos,T,draws,p_cap,p_flip,oracle4,oracle8,lo_tail,hi_tail,mc_tail,se_tail,lo_exact,hi_exact,mc_exact,se_exact\n";
    for(int row:{1,16,32}){
        assert(e.x.pos[row]==row&&e.x.seq[row]==0);
        gumbel::Vec a(V),z(V),u(V),l(V),v(V),g(V);
        for(int i=0;i<V;i++){
            a[i]=f.coarse[row*V+i];z[i]=e.ref[row*V+i];
            u[i]=a[i]+f.uncertainty(row,i);
            l[i]=a[i]-f.uncertainty(row,i);
            v[i]=min(u[i],f.high[row*V+i]+f.uncertainty(row,i,true));
            assert(z[i]>=l[i]&&z[i]<=v[i]);
        }
        for(double t:{.5,1.,2.}){
            gumbel::Race r(a,z,t);
            auto c=r.grouped(u,block,.005),d=r.grouped(v,block,.005);
            cout<<row<<','<<t<<','<<samples<<','<<r.beat(l)<<','<<r.beat(z)<<','
                <<sum(c.oracle)<<','<<sum(d.oracle);
            double ss[2]={},sq[2]={};
            for(int rep=0;rep<samples;rep++){
                int j=0;
                for(int i=0;i<V;i++){
                    g[i]=-t*log(-log(ldexp(double(rng()>>12)+.5,-52)));
                    if(a[i]+g[i]>a[j]+g[j])j=i;
                }
                const double inc=z[j]+g[j];
                int n[2]={};
                for(int b=0;b<V;b+=block){
                    bool tail=false,exact=false;
                    for(int i=b;i<b+block;i++){
                        tail|=(i!=j&&u[i]+g[i]>=inc);
                        exact|=(v[i]+g[i]>=inc);
                    }
                    n[0]+=tail;n[1]+=exact;
                }
                for(int k:{0,1}){ss[k]+=n[k];sq[k]+=double(n[k])*n[k];}
            }
            for(int k:{0,1}){
                double mean=ss[k]/samples;
                double se=sqrt(max(0.,sq[k]/samples-mean*mean)/(samples-1.));
                cout<<','<<sum(k?d.lo.exact:c.lo.tail)<<','<<sum(k?d.hi.exact:c.hi.tail)<<','<<mean<<','<<se;
            }
            cout<<'\n';
        }
    }
}
