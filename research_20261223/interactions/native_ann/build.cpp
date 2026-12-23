// Cache graph, upper-level seeds and complete reference decisions from the independent lane.
// No model-specific search code in this exporter is used in the timed loop.
#define BOUNDED
#include "../../memory/ann/lazy.cpp"
#include <cstdio>
static void write(void const* p,size_t n){ensure(fwrite(p,1,n,stdout)==n,"write");}
static void put(unsigned v){write(&v,sizeof(v));}
static void serialize(Row const& x){array<unsigned char,dim>a;for(int i=0;i<dim;i++)a[i]=unsigned(x[i]);write(a.data(),a.size());}
int main(int argc,char**argv){
 ensure(argc==3,"n queries");
 int n=atoi(argv[1]),nq=atoi(argv[2]);
 Index ix(n,nq,12,64);
 put(0x50524531);put(dim);put(n);put(nq);
 for(int i=0;i<n;i++){
    auto* p=ix.g.get_linklist0(i);
    unsigned l=ix.g.getListCount(p);ensure(l<=24,"degree");
    put(l);for(unsigned j=1;j<=24;j++)put(j<=l?p[j]:0);
 }
 for(auto& x:ix.data)serialize(x);
 Solver oracle(ix);
 for(auto& query:ix.queries){
    serialize(query);put(ix.seed(query,[](Id){}));
    for(int ef:{16,64,128}){
       auto t=oracle.exact(query,ef);put(t.steps.size());
       for(auto&s:t.steps){put(s.current.first);put(s.current.second);}
       ensure(t.final.size()==ef,"too small");
       for(auto [d,id]:t.final){put(d);put(id);}
    }
 }
}
