// Integer-dot pilot. Inputs and up rows are symmetric INT8. Exact activation
// quantizer at the output of gate*up. Counterfactual scoring within each layer.
#include <iomanip>
struct Quant {
    F q,scale,l1,l2;
    Quant(const F&x):q(x.size()),scale(x.size()/D),l1(scale.size()),l2(scale.size()){
        for(int i=0;i<scale.size();i++){
            float best=0;
            for(int j=i*D;j<(i+1)*D;j++)best=max(best,abs(x[j]));
            scale[i]=best/127.f;assert(scale[i]>0);
            int total=0,energy=0;
            for(int j=i*D;j<(i+1)*D;j++){
                int t=nearbyintf(x[j]/scale[i]);assert(abs(t)<=127);
                q[j]=t;total+=abs(t);energy+=t*t;
            }
            l1[i]=total;l2[i]=ceil(sqrt(double(energy)));
        }
    }
};
static int code(float z,float maxv,int q){return nearbyintf((z*q)/maxv);}
static void probe(int layer,const Input& in,const F& x,const F& gate,const F& up,const F& w){
    Quant a(x),b(w);
    auto dense=mul(a.q,b.q,in.n,D,M);
    F g(gate.size());
    for(size_t i=0;i<g.size();i++){
        g[i]=gate[i]/(1.f+expf(-gate[i]));
        assert(isfinite(g[i]));
    }
    if(!layer)cout<<"d,layer,shift,group,bits,count,groups,zeros,norm,simple,cert_s,cert_r,cert_nonzero,same4,same8,same16,incumbent,scaled_exact,rmse2,norm2\n";
    // All operands are signed 8-bit integers. D<=896 so exact absolute
    // integer dot products fit 24 significant bits even with same sign terms.
    for(int s:{1,2,3,4}){
        F hi(w.size());
        vector<int> wn(M);
        int mask=(1<<s)-1;
        for(int i=0;i<M;i++){
            int sum=0;
            for(int k=i*D;k<(i+1)*D;k++){
                int wi=int(b.q[k]);
                hi[k]=wi>>s;
                int rem=2*(wi&mask)-mask;
                sum+=rem*rem;
            }
            wn[i]=ceil(sqrt(double(sum)));
        }
        auto coarse=mul(a.q,hi,in.n,D,M);
        vector<int> asum(in.n);
        for(int i=0;i<in.n;i++)asum[i]=accumulate(a.q.begin()+i*D,a.q.begin()+(i+1)*D,0);
        for(int G:{128,M}){
            struct Sum{
                long long total=0,groups=0,zero=0,norm=0,simple=0,cert_s=0,cert_r=0,nz=0,four=0,eight=0,sixteen=0,scale=0;
                double inc=0,err=0,norm2=0;
            };
            Sum stats[2];
            vector<float> z(G),lo(G),high(G),bound(G),basic(G),raw(G),absz(G);
            for(int n=0;n<in.n;n++)for(int start=0;start<M;start+=G){
                float maximum=0,lower=0,baselower=0;
                for(int k=0;k<G;k++){
                    int j=start+k,i=n*M+j;
                    int dot=int(dense[i]);assert(dense[i]==dot);
                    int mid=2*int(coarse[i])*(1<<s)+mask*asum[n];
                    int simple=mask*int(a.l1[n]);
                    int r=min(simple,wn[j]*int(a.l2[n]));
                    assert(abs(2*dot-mid)<=r);
                    auto out=[&](int x){return g[i]*(x*(a.scale[n]*b.scale[j]));};
                    z[k]=out(dot);
                    lo[k]=out((mid-r)>>1);high[k]=out((mid+r+1)>>1);
                    if(high[k]<lo[k])swap(high[k],lo[k]);
                    assert(lo[k]<=z[k]&&z[k]<=high[k]);
                    bound[k]=max(abs(lo[k]),abs(high[k]));
                    float min_abs=lo[k]>0?lo[k]:high[k]<0?-high[k]:0;
                    lower=max(lower,min_abs);
                    auto t1=out((mid-simple)>>1),t2=out((mid+simple+1)>>1);
                    if(t2<t1)swap(t1,t2);
                    basic[k]=max(abs(t1),abs(t2));
                    baselower=max(baselower,t1>0?t1:t2<0?-t2:0);
                    raw[k]=abs(out(int(a.l2[n])*int(b.l2[j])));
                    absz[k]=abs(z[k]);maximum=max(maximum,absz[k]);
                }
                assert(maximum>0&&lower<=maximum&&baselower<=maximum);
                // Resolve every potential maximum before certifying other codes.
                float actual=0;
                for(int k=0;k<G;k++)if(bound[k]>=lower)actual=max(actual,absz[k]);
                assert(actual==maximum);
                for(int m=0;m<2;m++){
                    int q=m?127:7;auto&st=stats[m];st.groups++;st.inc+=lower/maximum;
                    bool mask4=true,mask8=true,mask16=true;
                    for(int k=0;k<G;k++){
                        ++st.total;
                        int exact=code(z[k],actual,q);
                        double err=z[k]-double(exact)*actual/q;
                        st.err+=err*err;st.norm2+=double(z[k])*z[k];
                        st.zero+=!exact;
                        st.norm+=raw[k]*(2*q)<actual;
                        st.simple+=basic[k]*(2*q)<baselower;
                        st.cert_s+=bound[k]*(2*q)<lower;
                        bool candidate=bound[k]>=lower;
                        st.scale+=candidate;
                        int p=code(lo[k],actual,q),t=code(high[k],actual,q);
                        bool proven=!candidate&&p==t;
                        if(proven)assert(exact==p);
                        st.cert_r+=proven;st.nz+=proven&&exact;
                        mask4&=proven;mask8&=proven;mask16&=proven;
                        if((k&3)==3){st.four+=4*mask4;mask4=true;}
                        if((k&7)==7){st.eight+=8*mask8;mask8=true;}
                        if((k&15)==15){st.sixteen+=16*mask16;mask16=true;}
                    }
                }
            }
            for(int l=0;l<2;l++){
                auto z=stats[l];cout<<setprecision(15)<<D<<','<<layer<<','<<s<<','<<G<<','<<(l?8:4)<<','<<z.total<<','<<z.groups<<','<<z.zero<<','<<z.norm<<','<<z.simple<<','<<z.cert_s<<','<<z.cert_r<<','<<z.nz<<','<<z.four<<','<<z.eight<<','<<z.sixteen<<','<<z.inc<<','<<z.scale<<','<<z.err<<','<<z.norm2<<'\n';
            }
        }
    }
}
