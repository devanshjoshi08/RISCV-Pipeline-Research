#include "proj.hh"
static F read_hidden(int n){
 F x(n*D);ifstream f("cache/hidden.f32",ios::binary);assert(f.read((char*)x.data(),x.size()*4));return x;
}
static uint64_t scramble(uint64_t x){
 x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);
}
static float noise(int i,int j){
 double u=ldexp(double(scramble(uint64_t(i)*V+j)>>12)+0.5,-52);
 return -log(-log(u));
}
static void measure(const Input& x,const F& ref,const F& y,const F& hn,const F& rn,const F& g, string tag,int bits){
 int n=x.n;
 for(int i=0;i<n;i++){
   if(x.pos[i]==0)continue;
   for(int T:{0,1}){
    double candidate=-1e80,maxlo=-1e80,best=-1e80,inc=-1e80,meanR=0;
    int bi=-1,ci=-1;
    for(int k=0;k<V;k++){
     int u=i*V+k;
     double p=T?g[u]:0;
     double a=y[u]+p,z=ref[u]+p,err=double(hn[i])*rn[k];
     assert(abs(a-z)<=err+.0005);
     if(z>best){best=z;bi=k;}
     if(a>candidate){candidate=a;ci=k;inc=z;}
     maxlo=max(maxlo,a-err);meanR+=err;
    }
    int possible=0,possible2=0,oracle=0;
    for(int k=0;k<V;k++){
     int u=i*V+k;double upper=y[u]+double(hn[i])*rn[k]+(T?g[u]:0)+.0005;
     possible+=upper>=maxlo-.0005;
     possible2+=upper>=inc;
     oracle+=upper>=best;
    }
    assert(oracle>=1&&possible2>=1);
    cout<<x.names[x.seq[i]]<<','<<x.pos[i]<<','<<tag<<','<<bits<<','<<T<<','<<(bi==ci)<<','<<meanR/V<<','<<possible<<','<<possible2<<','<<oracle<<','<<bi<<','<<ci<<'\n';
   }
 }
}
int main(){
 Model m;Input x;auto h=read_hidden(x.n),w=m.read("model.embed_tokens",V*D);
 auto ref=mul(h,w,x.n,D,V);F g(x.n*V);
 for(int i=0;i<x.n;i++)for(int k=0;k<V;k++)g[i*V+k]=noise(i,k);
 F hn(x.n),rn(V),z(V*D);
 for(int i=0;i<x.n;i++){
     double q=0;for(int j=0;j<D;j++)q+=double(h[i*D+j])*h[i*D+j];hn[i]=sqrt(q);
 }
 cout<<"series,pos,scheme,bits,T,match,meanradius,unrefined,incumbent,oracle,best,pred\n";
 for(int bits:{8,4,5,6})for(int mode:{0,1}){
    int L=(1<<(bits-1))-1;
    for(int r=0;r<V;r++){
        auto p=w.begin()+r*D;auto [lo,hi]=minmax_element(p,p+D);
        double lim=max(abs(double(*lo)),abs(double(*hi))),q=0;
        if(mode){
            double sum=0;for(int j=0;j<D;j++)sum+=double(p[j])*p[j];
            lim=min(lim,(bits==4?2.5:bits==5?2.8:bits==6?3.2:3.9)*sqrt(sum/D));
        }
        double step=max(lim/L,1e-20);
        for(int j=0;j<D;j++){
            float a=clamp(lround(p[j]/step),-long(L),long(L))*step;
            double e=double(a)-p[j];z[r*D+j]=a;q+=e*e;
        }
        rn[r]=sqrt(q);
    }
    auto y=mul(h,z,x.n,D,V);
    measure(x,ref,y,hn,rn,g,mode?"clip":"max",bits);
 }
 return 0;
}
