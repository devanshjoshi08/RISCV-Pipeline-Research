#include "mppcore.hh"
static int roundTo(int n,int q){return (n+q-1)/q*q;}
struct TensorHead{
 Metal& g;Buf W,X,Y,compact,selected,prepared,subset,ids,parents,tiles,out,length;
 int mr=16,nr=32,sg=1;
 TensorHead(Metal& device,Bench& e):g(device){
    W=g.buf(V*D*2);pack(W,e.w.data(),V*D);
    X=g.buf(256*D*2);Y=g.buf(256*V*4);compact=g.buf(256*D*2);
    prepared=g.buf(512*D*2);subset=g.buf(256*512*4);ids=g.buf(512*4);parents=g.buf(256*4);
    selected=g.buf(256*4);length=g.buf(4*4);
    tiles=g.buf(256*((V+2047)/2048)*sizeof(Best));out=g.buf(256*sizeof(Best));
 }
 void pack(Buf a,const float* p,int n){
    auto q=(uint16_t*)a.contents;
    for(int i=0;i<n;i++){
       uint32_t bits=bit_cast<uint32_t>(p[i]);assert(!(bits&65535));q[i]=bits>>16;
    }
 }
 void set(int rows){mr=rows;nr=mr==16?32:64;sg=mr/16;}
 void multiply(Cmd cm,Buf x,Buf w,Buf y,Meta m){
    assert(m.R%mr==0&&m.Vm%nr==0);
    g.dispatch(cm,mr==16?"tile16":mr==32?"tile32":"tile64",m.R/mr*(m.Vm/nr),{x,w,y},m,sg*32);
 }
 void gather(Cmd cm,Buf w,Buf indices,Buf dst,Meta m,int n){
    m.R=n;g.dispatch(cm,"packRows",(n*(D/8)+127)/128,{w,indices,dst},m);
 }
 void head(Cmd cm,Buf x,Meta m,int n){
    m.R=roundTo(n,mr);multiply(cm,x,W,Y,m);
    m.R=n;g.dispatch(cm,"partialDense",n*m.T,{Y,tiles},m);
    g.dispatch(cm,"finalDense",n,{tiles,out},m);
 }
};
struct Trial {
 const Forest& f;
 TensorHead& p;Metal& g;
 int B,N,C,S,R,off;
 Meta m;
 Trial(Bench& e,TensorHead& p,const Forest& f,int s,int batch):f(f),p(p),g(p.g),
   B(batch),N(f.n),C(N-1+f.len[s]),S(*max_element(f.depth.begin(),f.depth.end())+1),R(B*N),off(N*s){
   m={D,V,B,N,C,S,(V+2047)/2048,R,0};assert(B*C<=512&&R<=256&&m.T<=128);
   p.pack(p.X,f.h.data()+off*D,R*D);
   auto par=(int*)p.parents.contents;auto ids=(int*)p.ids.contents;
   for(int t=0;t<B;t++){
      assert(f.len[t+s]==f.len[s]);
      for(int j=0;j<N;j++){
         int z=(t+s)*N+j;
         if(j)ids[t*C+j-1]=f.id[z];
         par[t*N+j]=j?f.p[z]-(t+s)*N:-1;
      }
      auto& c=e.context[f.series[t+s]];copy_n(c.begin(),f.len[s],ids+t*C+N-1);
   }
 }
 int child(int z,int token)const{
    for(int k:f.children[off+z])if(f.id[k]==token)return k-off;
    return -1;
 }
 void route(Cmd cm){
    Meta a=m;a.Vm=roundTo(B*C,p.nr);a.R=roundTo(R,p.mr);
    p.gather(cm,p.W,p.ids,p.prepared,m,B*C);
    p.multiply(cm,p.X,p.prepared,p.subset,a);
    g.dispatch(cm,"selectPath",1,{p.subset,p.ids,p.parents,p.selected,p.length},a,32);
    p.gather(cm,p.X,p.selected,p.compact,m,B*S);
 }
 void finish(Stats& r,vector<int>& pred){
    for(int t=0;t<B;t++){
       int z=t*N;
       while(z>=0){
          assert(pred[z]>=0&&pred[z]<V);
          r.path.push_back(pred[z]);r.visited++;z=child(z,pred[z]);
       }
       r.path.push_back(-1);
    }
 }
 Stats run(int mode){
    auto t=Clock::now();
    Stats r;auto cm=g.command();
    if(mode)route(cm);
    int n=mode?B*S:R;
    p.head(cm,mode?p.compact:p.X,m,n);
    g.wait(cm,r);
    r.rows=roundTo(n,p.mr);
    auto y=(Best*)p.out.contents;auto sel=(int*)p.selected.contents;
    vector<int> pred(R,-1);
    for(int j=0;j<n;j++){
       int z=mode?sel[j]:j;
       if(z>=0){r.active++;pred[z]=y[j].i;}
    }
    finish(r,pred);r.wall=elapsed(t);return r;
 }
 Stats chain(){
   auto start=Clock::now();
   Stats r;vector<int> pred(R,-1);vector<int> roots;
   for(int t=0;t<B;t++)roots.push_back(t*N);
   while(!roots.empty()){
     int* sel=(int*)p.selected.contents;int n=0;
     for(int z:roots)while(z>=0){
       sel[n++]=z;
       if(f.children[z+off].empty())break;
       z=f.children[z+off][0]-off;
     }
     auto cm=g.command();p.gather(cm,p.X,p.selected,p.compact,m,n);p.head(cm,p.compact,m,n);
     g.wait(cm,r);r.rows+=roundTo(n,p.mr);r.active+=n;
     auto y=(Best*)p.out.contents;for(int i=0;i<n;i++)pred[sel[i]]=y[i].i;
     vector<int> next;
     for(int z:roots){
        while(z>=0&&pred[z]>=0)z=child(z,pred[z]);
        if(z>=0)next.push_back(z);
     }
     roots=std::move(next);
   }
   finish(r,pred);r.wall=elapsed(start);return r;
 }
 pair<long,long> check(){
    auto truth=run(0);
    auto y=(float*)p.Y.contents;
    auto ids=(int*)p.ids.contents;
    auto cm=g.command();route(cm);Stats st;g.wait(cm,st);
    auto sel=(int*)p.selected.contents;auto small=(float*)p.subset.contents;
    int q=roundTo(B*C,p.nr);long probed=0,selected=0;
    for(int z=0;z<R;z++)for(int k=0;k<C;k++){
       int j=(z/N)*C+k;
       assert(y[z*V+ids[j]]==small[z*q+j]);probed++;
    }
    F save(B*S*V);
    for(int i=0;i<B*S;i++)if(sel[i]>=0)copy_n(y+sel[i]*V,V,save.begin()+i*V);
    auto alt=run(1);
    assert(alt.path==truth.path);
    for(int i=0;i<B*S;i++)if(sel[i]>=0){
       assert(!memcmp(y+i*V,save.data()+i*V,V*4));selected+=V;
    }
    return {probed,selected};
 }
};
