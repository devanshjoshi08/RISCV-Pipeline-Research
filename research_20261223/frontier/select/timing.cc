#include "proj.hh"
#include <chrono>
using Clock=chrono::steady_clock;
static double elapsed(Clock::time_point a){return chrono::duration<double,micro>(Clock::now()-a).count();}
struct Engine {
 Model m;
 F w=m.read("model.embed_tokens",V*D);
 Input x;
 F h=F(x.n*D);
 vector<float> scratch;
 double checksum=0;
 Engine(){
    ifstream f(sizeof(int)&&D==576?"cache/hidden.f32":"cache/q.hidden.f32",ios::binary);
    assert(f.read((char*)h.data(),h.size()*4));
 }
 void run(int batch,int nodes,int needed,int chunk,bool reduce,int round){
    int n=batch*nodes,l=batch*needed;
    assert(n<=x.n&&l<=x.n);
    F compact(l*D);
    F best(n,-INFINITY);vector<int> labels(n);
    vector<int> choices(n);
    scratch.resize(l*chunk);
    fill(scratch.begin(),scratch.end(),0);
    auto t=Clock::now();
    if(needed<nodes) {
      for(int p=0;p<batch;p++) {
        int offset=p*nodes;
        for(int j=0;j<nodes/2;j++) {
           int left=offset+j*2+1,right=left+1;
           int id1=x.ids[left],id2=x.ids[right];
           const float* q=h.data()+(offset+j)*D;
           float a=cblas_sdot(D,q,1,w.data()+id1*D,1),b=cblas_sdot(D,q,1,w.data()+id2*D,1);
           choices[offset+j]=a>b||(a==b&&id1<id2)?left:right;
        }
        int cur=offset;
        for(int i=0;i<needed;i++){
           copy_n(h.data()+cur*D,D,compact.data()+(p*needed+i)*D);
           if(i+1<needed)cur=choices[cur];
        }
      }
    }
    double prep=elapsed(t),mat=0;
    const float* src=needed<nodes?compact.data():h.data();
    for(int b=0;b<V;b+=chunk) {
        int size=min(chunk,V-b);auto start=Clock::now();
        cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,l,size,D,1,src,D,w.data()+b*D,D,0,scratch.data(),size);
        mat+=elapsed(start);
        if(reduce)for(int j=0;j<l;j++){
          auto* y=scratch.data()+j*size;
          float m=best[j];int id=labels[j];
          for(int k=0;k<size;k++)if(y[k]>m){m=y[k];id=k+b;}
          best[j]=m;labels[j]=id;
        }
    }
    double total=elapsed(t);
    checksum+=scratch[0]+(reduce?best[0]+labels[0]:0);
    if(round>=0)cout<<D<<','<<batch<<','<<nodes<<','<<needed<<','<<chunk<<','<<reduce<<','<<round<<','<<prep<<','<<mat<<','<<total<<'\n';
 }
};
int main(){
 Engine e;
 cout<<"dim,batch,nodes,width,chunk,reduce,round,prep,mat,total\n";
 for(int batch:{1,4})for(int nodes:{31,63})for(int chunk:{1024,8192})for(int rep=-1;rep<4;rep++){
   for(int rev:{0,1})e.run(batch,nodes,((rep+rev)&1)?(nodes==31?5:6):nodes,chunk,true,rep);
 }
 cerr<<e.checksum<<'\n';
}
