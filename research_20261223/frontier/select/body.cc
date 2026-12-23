#include "body.hh"
// Prefix KV fixed. Run all target layers on given proposal trees, then the head.
struct Verify:Tree{
 int P=0;
 explicit Verify(const F& w):Tree(w){}
 F encode(int base){
   const int n=nodes.size()-base;F x(n*D);
   for(int i=0;i<n;i++)copy_n(w.begin()+nodes[base+i].tok*D,D,x.begin()+i*D);
   for(int l=0;l<NL;l++){
       ks[l].resize(base*K);vs[l].resize(base*K);
       x=layer(l,base,std::move(x));
   }
   return x;
 }
 void prefill(Bench& e,const Forest& f,int s,int B) {
    nodes.clear();
    vector<int> last;
    for(int v=s;v<s+B;v++){
       int p=-1;const auto& tok=e.context[f.series[v]];
       assert(tok[f.len[v]-1]==f.id[f.n*v]);
       for(int j=0;j<f.len[v]-1;j++)p=add(p,tok[j],v,0,false);
       last.push_back(p);
    }
    P=nodes.size();
    encode(0);
    for(int v=s;v<s+B;v++)for(int z=v*f.n;z<(v+1)*f.n;z++){
        int j=add(f.p[z]<0?last[v-s]:P+f.p[z]-s*f.n,f.id[z],v,0,false);
        assert(j==P+z-s*f.n);
    }
    for(int l=0;l<NL;l++){ks[l].reserve(nodes.size()*K);vs[l].reserve(nodes.size()*K);}
 }
 double compute(Bench& e,Forest& f,int s,int B,int mode){
    auto t=Clock::now();
    auto x=norm(encode(P),final);
    for(int j=0;j<x.size();j++)f.h[s*f.n*D+j]=narrow(x[j]);
    if(mode){
       double mu=(D+6)*ldexp(1.,-24);
       for(int i=s*f.n;i<(s+B)*f.n;i++)f.nBound[i]=float(2.001*mu/(1-mu)*e.maxw*::norm(f.h.data()+i*D)+1e-5);
    }
    return elapsed(t);
 }
};
// Group four distinct prompts of identical prefix length in B=4 cases.
void permute(Forest& f){
    Forest g=f;
    for(int i=0;i<16;i++){
       int j=(i%8)*2+i/8;
       f.series[i]=g.series[j];f.len[i]=g.len[j];
       int off=(i-j)*f.n;
       for(int x=j*f.n;x<(j+1)*f.n;x++){
          int y=x+off;f.p[y]=g.p[x]<0?-1:g.p[x]+off;
          f.id[y]=g.id[x];f.depth[y]=g.depth[x];f.nBound[y]=g.nBound[x];
          f.children[y]=g.children[x];
          for(int& c:f.children[y])c+=off;
          copy_n(g.h.begin()+x*D,D,f.h.begin()+y*D);
       }
    }
}
int main(int argc,char**argv){
 int reps=argc>1?atoi(argv[1]):1;
 int limit=argc>2?atoi(argv[2]):16;
 Bench e;Verify engine(e.w);
 cout<<"dim,kind,batch,chunk,request,rep,mode,active,needed,probes,suspect,replayed,prep,gemm,reduce,replay,passes,head,body,total,drift\n";
 for(string kind:{"latebeam","latebinary"}){
   Forest f(kind,e.maxw);assert(f.trees==16);permute(f);
   const F archive=f.h;
   for(int B:{4,1})for(int CH:{1024}){
     e.scratch.resize(B*f.n*CH);e.compact.resize(B*f.n*D);
     for(int s=0;s<limit;s+=B){
       engine.prefill(e,f,s,B);
       for(int rep=0;rep<reps;rep++){
         Run r[2];F h;
         for(int a=0;a<2;a++){
           int arm=(a+s/B+rep)%2,mode=arm?5:0;
           auto t=Clock::now();
           double body=engine.compute(e,f,s,B,mode);
           Run v=e.run(f,s,B,CH,false,mode);
           double all=elapsed(t);
           int drift=0,start=s*f.n*D;
           for(int j=start;j<start+B*f.n*D;j++)drift+=f.h[j]!=archive[j];
           if(!a)h=f.h;else assert(h==f.h);
           cout<<D<<','<<kind<<','<<B<<','<<CH<<','<<s<<','<<rep<<','<<mode<<','<<v.nodes<<','<<v.visited<<','<<v.probes<<','<<v.suspect<<','<<v.rescans<<','<<v.prepare<<','<<v.mat<<','<<v.reduce<<','<<v.replay<<','<<v.passes<<','<<v.total<<','<<body<<','<<all<<','<<drift<<endl;
           r[arm]=std::move(v);
         }
         assert(r[0].path==r[1].path);
         for(int i=0;i<r[0].pred.size();i++)if(r[1].pred[i]>=0)assert(r[1].pred[i]==r[0].pred[i]);
       }
     }
   }
 }
}
