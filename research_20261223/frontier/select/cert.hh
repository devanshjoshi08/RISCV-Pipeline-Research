#pragma once
#define main old_raw_screen
#include "screen.cc"
#undef main
#include <set>
// RNE BF16 for hidden and scales. Rounding-bound norms stored as upward-rounded FP16.
static float bf(float x){
 uint32_t u=bit_cast<uint32_t>(x);
 return bit_cast<float>((u+0x7fff+((u>>16)&1u))&0xffff0000u);
}
static float upper16(double x){
 assert(x>=0&&x<65504);_Float16 y=x;
 if(float(y)<x)y=bit_cast<_Float16>(uint16_t(bit_cast<uint16_t>(y)+1));
 assert(float(y)>=x&&isfinite(float(y)));return float(y);
}
static double en2(double x){return x*x;}
struct Eval {
    Model m; Input x; F w=m.read("model.embed_tokens",V*D),h=read_hidden(x.n),ref,g,hn;
    Eval(){
      for(float& v:h)v=bf(v);
      ref=mul(h,w,x.n,D,V);g.resize(x.n*V);
      hn.resize(x.n);
      for(int i=0;i<x.n;i++){
        double q=0;
        for(int j=0;j<D;j++)q+=en2(h[i*D+j]);
        hn[i]=upper16(sqrt(q)*(1+1e-12));
        for(int j=0;j<V;j++)g[i*V+j]=noise(i,j);
      }
    }
};
struct Filter {
    Eval& t;
    vector<int> cold,hot;
    F coarse,r4,r8,margin,qnorm,high;
    int group,bits,fold;
    bool cascade,peak;
    string name;
    int scaleCount()const{return (cold.size()+group-1)/group;}
    int firstBytes()const {
        return (cold.size()*bits+7)/8+hot.size()*2+scaleCount()*2+(cascade?6:4);
    }
    int lowerBytes()const{return cascade?((cold.size()+63)/64)*32:0;}
    Filter(Eval& eval,int f,int nHot,int granule,int b,bool staged,bool weight_only=false)
        :t(eval),group(granule),bits(b),fold(f),cascade(staged),peak(weight_only){
        assert(!staged||b==4);
        name=string(peak?"peak":"act")+to_string(nHot)+"g"+to_string(group)+"b"+to_string(bits)+(cascade?"plus":"");
        vector<double> energy(D);
        if(!peak){
           for(int i=0;i<t.x.n;i++)if(t.x.pos[i]>0&&t.x.seq[i]%2!=fold)
             for(int j=0;j<D;j++)energy[j]+=en2(t.h[i*D+j]);
        }else{
           for(int i=0;i<V;i++){int p=0;for(int j=0;j<D;j++)if(abs(t.w[i*D+j])>abs(t.w[i*D+p]))p=j;energy[p]++;}
        }
        vector<int> ord(D);iota(ord.begin(),ord.end(),0);
        stable_sort(ord.begin(),ord.end(),[&](int a,int b){return energy[a]>energy[b];});
        hot.assign(ord.begin(),ord.begin()+nHot);cold.assign(ord.begin()+nHot,ord.end());
        sort(cold.begin(),cold.end());
        qnorm.resize(t.x.n);
        for(int i=0;i<t.x.n;i++){
          double q=0;for(int j:cold)q+=en2(t.h[i*D+j]);qnorm[i]=upper16(sqrt(q)*(1+1e-12));
        }
        F z=t.w,low;
        if(cascade)low.assign(V*D,0);
        r4.resize(V);r8.resize(V);margin.resize(V);
        for(int i=0;i<V;i++){
            const float* w=t.w.data()+i*D;
            double orig=0,n4=0,nd=0,er4=0,er8=0;
            for(int j=0;j<D;j++)orig+=en2(w[j]);
            for(int j:hot)n4+=en2(w[j]);
            for(int b0=0;b0<cold.size();b0+=group){
                int hi=min(b0+group,(int)cold.size());
                float mx=0;for(int q=b0;q<hi;q++)mx=max(mx,abs(w[cold[q]]));
                int L=(1<<(cascade?8:bits))-1;
                float s=bf(mx/L);
                for(int q=b0;q<hi;q++){
                    int j=cold[q];
                    int code=s?clamp(int(lround((double(w[j])/s+L)/2)),0,L):0;
                    int a=cascade?32*(code>>4)-240:2*code-L;
                    int d=cascade?2*(code&15)-15:0;
                    assert(a+d==2*code-L);
                    float v=a*s,delta=d*s;
                    z[i*D+j]=v;if(cascade)low[i*D+j]=delta;
                    er4+=en2(double(w[j])-v);er8+=en2(double(w[j])-v-delta);
                    n4+=en2(v);nd+=en2(delta);
                }
            }
            r4[i]=upper16(sqrt(er4)*(1+1e-12));r8[i]=upper16(sqrt(er8)*(1+1e-12));
            // conservative relative error envelope for FP32 reduction plus final add
            constexpr double mu=double(D+4)*(1./16777216.);
            margin[i]=upper16((mu/(1-mu))*(sqrt(orig)+sqrt(n4)+sqrt(nd))*(1+1e-10));
        }
        coarse=mul(t.h,z,t.x.n,D,V);
        if(cascade){
            z.clear();z.shrink_to_fit();high=mul(t.h,low,t.x.n,D,V);
            for(int i=0;i<t.x.n*V;i++)high[i]+=coarse[i];
        }
    }
    double uncertainty(int i,int r,bool deep=false)const{
        return (double(t.hn[i])*margin[r]+double(qnorm[i])*(deep?r8[r]:r4[r]))*(1+1e-12)+1e-12;
    }
};
