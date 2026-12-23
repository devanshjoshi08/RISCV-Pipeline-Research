#include "reject_nom.hh"
static Vec residual(const float* raw,Proposal& q){
    Vec v=rejection::weights(raw,V);
    for(int k=0;k<4;k++){
       double mass=rejection::sum(v);
       for(int h=0;h<V;h++)v[h]=max(0.,v[h]/mass-q.q[h]/q.Q[k]);
    }
    return v;
}
int main(){
 @autoreleasepool{
    Metal g;Bench e;TensorHead p(g,e);p.set(32);
    Forest f("reject4",e.maxw);permute(f);InputDraw a(4,f.n);Trial c(e,p,f,8,1);Reject r(c,e,a);
    auto full=r.run(0,7);
    assert(full.st.path.size()==3&&full.st.path.at(0)==284);
    auto ptr=(float*)p.Y.contents;
    F cpu(c.N*V),tile(c.N*1024),gpu(ptr,ptr+c.N*V);
    for(int k=0;k<V;k+=1024){
       cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,c.N,1024,D,1,f.h.data()+c.off*D,D,e.w.data()+k*D,D,0,tile.data(),1024);
       for(int j=0;j<c.N;j++)copy_n(tile.data()+j*1024,1024,cpu.data()+j*V+k);
    }
    for(int mode:{1,2,3})assert(r.run(mode,7).st.path==full.st.path);
    auto u=rejection::uniform(3,1,1,0,7);
    auto ca=residual(cpu.data()+V,r.draft[1]),ga=residual(gpu.data()+V,r.draft[1]);
    int rc=rejection::choose(ca,u),rg=rejection::choose(ga,u);
    assert(rc==9095&&rg==full.st.path[1]);
    double diff=0;for(int j=0;j<V;j++)diff=max(diff,double(abs(cpu[V+j]-gpu[V+j])));
    cout.precision(16);
    cout<<"maxlogit,u,mode,winner,cdf_to_9094,cdf_to_9095,cdf_to_GPU\n";
    for(int k:{0,1}){
       auto& v=k?ga:ca;
       auto cdf=[&](int x){Vec part(v.begin(),v.begin()+x+1);return rejection::sum(part)/rejection::sum(v);};
       cout<<diff<<','<<u<<','<<(k?"gpu":"cpu")<<','<<(k?rg:rc)<<','<<cdf(9094)<<','<<cdf(9095)<<','<<cdf(rg)<<'\n';
    }
 }
 return 0;
}
