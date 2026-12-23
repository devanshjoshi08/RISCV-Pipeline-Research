#define main plain_screen
#include "screen.cc"
#undef main
int main(int argc,char**argv){
 Model m;Input x;auto h=read_hidden(x.n),w=m.read("model.embed_tokens",V*D);
 auto ref=mul(h,w,x.n,D,V);F g(x.n*V);
 for(int i=0;i<x.n;i++)for(int k=0;k<V;k++)g[i*V+k]=noise(i,k);
 F hn(x.n),rn(V),z(V*D),gamma=m.read("model.norm",D);
 cout<<"series,pos,scheme,bits,T,match,meanradius,unrefined,incumbent,oracle,best,pred\n";
 for(int fold=0;fold<2;fold++){
    Input xx=x;
    vector<double> energy(D),weight(D),maxct(D);
    for(int i=0;i<x.n;i++)if(x.seq[i]%2!=fold&&x.pos[i]){
        xx.pos[i]=0;
        for(int j=0;j<D;j++)energy[j]+=double(h[i*D+j])*h[i*D+j];
    }
    for(int i=0;i<V;i++){
      int top=0;
      for(int j=0;j<D;j++){weight[j]+=double(w[i*D+j])*w[i*D+j];if(abs(w[i*D+j])>abs(w[i*D+top]))top=j;}
      maxct[top]++;
    }
    auto rank=[&](const auto& e){
        vector<int> p(D);iota(p.begin(),p.end(),0);
        stable_sort(p.begin(),p.end(),[&](int a,int b){return e[a]>e[b];});return p;
    };
    vector<int> hot=rank(energy),peak=rank(maxct),norm=rank(gamma);
    cerr<<"fold "<<fold<<" top";for(int j=0;j<16;j++)cerr<<' '<<hot[j];cerr<<", weight ";for(int j=0;j<16;j++)cerr<<' '<<peak[j];cerr<<'\n';
    for(int bits:{4,5})for(int scheme=0;scheme<10;scheme++){
        vector<double> scale(D,1);
        int nout=0,group=D;string name;
        auto* order=&hot;
        if(scheme<=3){nout=1<<(scheme+2);name="hot"+to_string(nout);}
        if(scheme==4){nout=16;order=&peak;name="peak16";}
        if(scheme==5){nout=16;order=&norm;name="gamma16";}
        if(scheme==6){nout=16;group=64;name="hot16group64";}
        if(scheme==7){group=64;name="group64";}
        if(scheme==8){name="whiten";}
        if(scheme==9){nout=16;name="hot16white";}
        vector<int> lift(D,0);for(int j=0;j<nout;j++)lift[(*order)[j]]=1;
        if(scheme>=8)for(int j=0;j<D;j++)scale[j]=sqrt(max(1e-10,energy[j]));
        for(int i=0;i<x.n;i++){
            double q=0;for(int j=0;j<D;j++)if(!lift[j])q+=double(h[i*D+j])*h[i*D+j]/scale[j];hn[i]=sqrt(q);
        }
        int L=(1<<(bits-1))-1;
        for(int r=0;r<V;r++){
            auto p=w.begin()+r*D;double sum=0;
            for(int block=0;block<D;block+=group){
              double lim=0;
              for(int j=block;j<block+group;j++)if(!lift[j])lim=max(lim,double(abs(p[j])));
              double step=max(lim/L,1e-20);
              for(int j=block;j<block+group;j++){
                float a=lift[j]?p[j]:float(clamp(lround(p[j]/step),-long(L),long(L))*step);
                double e=double(a)-p[j];z[r*D+j]=a;sum+=e*e*scale[j];
              }
            }
            rn[r]=sqrt(sum);
        }
        auto y=mul(h,z,x.n,D,V);
        measure(xx,ref,y,hn,rn,g,name,bits);
    }
 }
 return 0;
}
