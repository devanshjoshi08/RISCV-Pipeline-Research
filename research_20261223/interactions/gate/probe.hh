#include <iomanip>
static void probe(int layer,const Input&in,const F& x,const F& gate,const F& up,const F& w){
    vector<double> wn(M), xn(in.n);
    for(int i=0;i<M;i++){
        double sum=0;for(int j=0;j<D;j++)sum+=double(w[i*D+j])*w[i*D+j];
        wn[i]=sqrt(sum);
    }
    for(int n=0;n<in.n;n++){
        double sum=0;for(int j=0;j<D;j++)sum+=double(x[n*D+j])*x[n*D+j];
        xn[n]=sqrt(sum);
    }
    if(!layer)cout<<"d,layer,group,bits,count,groups,gate_zero,cauchy_all,cauchy_first,cauchy_gate,cauchy_top1,cauchy_top4,cauchy_first16,cauchy_live,incmax,incfirst16,zeros,err2,x2\n";
    vector<float> silu(gate.size()),v(gate.size());
    vector<double> bound(gate.size());
    for(size_t i=0;i<gate.size();i++){
        silu[i]=gate[i]/(1.f+expf(-gate[i]));
        v[i]=abs(silu[i]*up[i]);
        assert(isfinite(v[i]));
        bound[i]=1.0002*abs(double(silu[i]))*wn[i%M]*xn[i/M];
        assert(v[i]<=bound[i]);
    }
    for(int G:{32,128,M}){
        struct Counters{
            long long total=0,groups=0,gzero=0,oracle=0,first=0,gatemax=0,top1=0,top4=0,f16=0,live=0,zero=0;
            double err=0,norm=0,qmax=0,qf16=0;
        };
        Counters map[3];
        int levels[]={7,31,127};
        for(int n=0;n<in.n;n++)for(int a=n*M;a<(n+1)*M;a+=G){
            array<int,4> fast={-1,-1,-1,-1};
            int main_gate=a;
            float maximum=0,first16=0;
            for(int i=a;i<a+G;i++){
                maximum=max(maximum,v[i]);if(i<a+G/16)first16=max(first16,v[i]);
                if(abs(silu[i])>abs(silu[main_gate]))main_gate=i;
                for(int k=3;k>=0;k--){
                    if(fast[k]>=0&&bound[fast[k]]>=bound[i])break;
                    if(k<3)fast[k+1]=fast[k];
                    fast[k]=i;
                }
            }
            assert(fast[3]>=0&&maximum>0);
            float top1=v[fast[0]],top4=top1;
            for(int i:fast)top4=max(top4,v[i]);
            for(int r=0;r<3;r++){
                auto&z=map[r];int q=levels[r];
                z.groups++;z.total+=G;
                z.qmax+=top1/maximum;z.qf16+=first16/maximum;
                double running=0;
                for(int i=a;i<a+G;i++){
                    double rounded=nearbyint(double(v[i])*q/maximum);
                    double dev=v[i]-rounded*maximum/q;
                    z.err+=dev*dev;z.norm+=double(v[i])*v[i];
                    z.zero+=rounded==0;
                    double margin=2*q*bound[i];
                    z.gzero+=silu[i]==0;
                    z.oracle+=margin<maximum;
                    z.first+=margin<v[a]&&i!=a;
                    z.gatemax+=margin<v[main_gate]&&i!=main_gate;
                    z.top1+=margin<top1&&i!=fast[0];
                    z.top4+=margin<top4&&i!=fast[0]&&i!=fast[1]&&i!=fast[2]&&i!=fast[3];
                    z.f16+=margin<first16&&i>=a+G/16;
                    z.live+=margin<running;
                    running=max(running,double(v[i]));
                    if(margin<maximum)assert(rounded==0);
                }
            }
        }
        for(int r=0;r<3;r++){
            auto z=map[r];
            cout<<setprecision(15)<<D<<','<<layer<<','<<G<<','<<4+r*2<<','<<z.total<<','<<z.groups<<','<<z.gzero<<','<<z.oracle<<','<<z.first<<','<<z.gatemax<<','<<z.top1<<','<<z.top4<<','<<z.f16<<','<<z.live<<','<<z.qmax<<','<<z.qf16<<','<<z.zero<<','<<z.err<<','<<z.norm<<'\n';
        }
    }
}
