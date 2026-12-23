// Adaptive exact code stopping under dynamic, unknown output group normalization.
// Endpoint uncertainty is weighted by the exact per-input L1 norm, no row metadata.
#include <iomanip>
struct QMatrix{
    F q,scale;
    vector<int>pos,neg;
    QMatrix(const F& x,int bits):q(x.size()),scale(x.size()/D),pos(scale.size()),neg(scale.size()){
        int top=(1<<(bits-1))-1;
        for(int row=0;row<scale.size();row++){
            float m=0;
            for(int k=row*D;k<(row+1)*D;k++)m=max(m,abs(x[k]));
            scale[row]=m/top;assert(scale[row]>0);
            for(int k=row*D;k<(row+1)*D;k++){
                int v=nearbyintf(x[k]/scale[row]);assert(abs(v)<=top);
                q[k]=v;(v>=0?pos[row]:neg[row])+=v;
            }
        }
    }
};
struct Count{
    long long count=0,bits=0,zero=0,active=0,lines=0,lines4=0,exact=0,lower=0,oracle=0;
    void emit(int layer,int W,int G,int q){
        cout<<D<<','<<layer<<','<<W<<','<<G<<','<<q<<','<<count<<','<<bits<<','<<zero<<','<<active<<','<<lines<<','<<lines4<<','<<exact<<','<<lower<<','<<oracle<<'\n';
    }
};
static float scaled(float y,int q,float m){
    assert(m>0);return nearbyintf((y*q)/m);
}
static constexpr int G=128;
static int bitlines(const bool* need){
    // Contiguous by row within one low-bit plane, group is line aligned.
    int last=-1,count=0;
    for(int j=0;j<G;j++)if(need[j]){
        int first=j*D/512,end=((j+1)*D-1)/512;
        count+=end-first+(first>last);
        last=end;
    }
    return count;
}
static void probe(int layer,const Input& in,const F& x,const F& gate,const F&,const F& w){
    if(!layer)cout<<"d,layer,w_bits,group,out_bits,count,bits,zero,batches4,saved_line_bits,saved_line_bits4,saved_bits,saved_zeros_only,oracle_scale_bits\n";
    QMatrix a(x,8);F g(gate.size());
    for(size_t i=0;i<gate.size();i++)g[i]=gate[i]/(1.f+expf(-gate[i]));
    for(int W:{8,4}){
        QMatrix b(w,W);
        int low=W/2;
        array<F,5> dot{};
        for(int s=0;s<=low;s++){
            F hi(w.size());
            for(int k=0;k<w.size();k++)hi[k]=int(b.q[k])>>s;
            dot[s]=mul(a.q,hi,in.n,D,M);
        }
        for(int bits:{4,8}){
            if(W==4&&bits==8)continue;
            Count c;int q=(1<<(bits-1))-1;
            for(int base=0;base<in.n;){
                int limit=base+1;
                while(limit<in.n&&in.seq[limit]==in.seq[base]&&limit-base<4)++limit;
                bool full=limit==base+4;
                for(int start=0;start<M;start+=G){
                    bool batch[5][G]{};
                    for(int n=base;n<limit;n++){
                        float z[G],vmax=0;int code[G];
                        auto out=[&](int j,int d){return g[n*M+start+j]*(d*(a.scale[n]*b.scale[start+j]));};
                        for(int j=0;j<G;j++){
                            z[j]=out(j,int(dot[0][n*M+start+j]));vmax=max(vmax,abs(z[j]));
                        }
                        assert(vmax>0);
                        for(int j=0;j<G;j++){
                            code[j]=scaled(z[j],q,vmax);
                            c.zero+=!code[j];
                        }
                        c.count+=G;c.bits+=G*W;
                        bool done[G]{},weak[G]{},ideal[G]{};
                        float lower=0,upper=INFINITY;
                        for(int s=low;s>=1;--s){
                            int left=((1<<s)-1)*a.neg[n],right=((1<<s)-1)*a.pos[n];
                            float l=0,u=0,lo[G],hi[G];
                            for(int j=0;j<G;j++){
                                int i=n*M+start+j;
                                auto v=int(dot[s][i])*(1<<s);
                                lo[j]=out(j,v+left);hi[j]=out(j,v+right);
                                if(hi[j]<lo[j])swap(hi[j],lo[j]);
                                assert(lo[j]<=z[j]&&z[j]<=hi[j]);
                                if(!done[j]){
                                    u=max(u,max(abs(lo[j]),abs(hi[j])));
                                    l=max(l,max(lo[j],-hi[j]));
                                }
                            }
                            lower=max(lower,l);upper=min(upper,u);
                            assert(lower<=vmax&&upper>=vmax);
                            bool need[G]{};
                            for(int j=0;j<G;j++){
                                float top=max(abs(lo[j]),abs(hi[j]));
                                if(top<vmax&&scaled(lo[j],q,vmax)==scaled(hi[j],q,vmax))ideal[j]=true;
                                if(!done[j]&&top<lower){
                                    float a0=scaled(lo[j],q,lo[j]>0?upper:lower);
                                    float a1=scaled(hi[j],q,hi[j]>0?lower:upper);
                                    if(a0==a1){
                                        assert(a0==code[j]);
                                        done[j]=true;
                                        if(!a0)weak[j]=true;
                                    }
                                }
                                assert(!done[j]||ideal[j]);
                                need[j]=!done[j];batch[s][j]|=need[j];
                                c.exact+=done[j];c.lower+=weak[j];c.oracle+=ideal[j];
                            }
                            c.lines+=G*D-512*bitlines(need);
                        }
                    }
                    if(full){
                        c.active+=G;
                        for(int s=low;s>=1;--s)c.lines4+=G*D-512*bitlines(batch[s]);
                    }
                }
                base=limit;
            }
            c.emit(layer,W,G,bits);
        }
    }
}
