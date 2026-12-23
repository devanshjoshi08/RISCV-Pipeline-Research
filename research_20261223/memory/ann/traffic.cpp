#define BOUNDED
#include "lazy.cpp"
#include "capacity.hh"
template<size_t ways> struct CacheModel{
 vector<array<U,ways>> data;
 CacheModel(size_t bytes,size_t line):data(bytes/line/ways){ensure((data.size()&(data.size()-1))==0,"bad sets");}
 bool access(U line){
   auto& s=data[line&(data.size()-1)];U next=line+1;
   for(auto &v:s){swap(v,next);if(next==line+1)return true;if(!next)return false;}
   return false;
 }
};
struct Levels{
 int line;CacheModel<12> l1;CacheModel<8> l2;CacheModel<16> l3;
 unsigned stat[5][4]{};
 Levels(int width,int mb):line(width),l1(48*1024,width),l2(1024*1024,width),l3(size_t(mb)<<20,width){}
 void access(U addr,int cls){
   auto &r=stat[cls];auto x=addr/line;
   r[0]++;if(l1.access(x))return;
   r[1]++;if(l2.access(x))return;
   r[2]++;if(l3.access(x))return;
   r[3]++;
 }
};
struct Variant{
 int mode,width,reuse;size_t cap;Levels model;
 Variant(int m,int w,int r,size_t c,int line,int mb):mode(m),width(w),reuse(r),cap(c),model(line,mb){}
 void run(const Index& ix,const Transcript&t,int ef,int query,int k,int mb){
    auto part=[&](Id id,U base,int cls){
      auto a=base+U(id)*(dim/2);
      for(auto l=a/model.line;l<=(a+dim/2-1)/model.line;l++)model.access(l*model.line,cls);
    };
    auto head=[&](Id id){part(id,0,0);};
    auto fetch=[&](Id id){
       if(reuse)part(id,0,1);
       part(id,1ULL<<31,2);
    };
    auto expand=[&](Id id){
       auto p=ix.g.get_linklist0(id);
       int count=ix.g.getListCount(p);
       U a=(1ULL<<32)+U(id)*(8*ix.degree+4);
       for(U line=a/model.line;line<=(a+(1+count)*4-1)/model.line;line++)model.access(line*model.line,3);
       for(int j=1;j<=count;j++)model.access((1ULL<<33)+U(p[j])*2,4);
    };
    memset(model.stat,0,sizeof(model.stat));
    Id root=t.steps[0].current.second;head(root);fetch(root);
    auto a=bounded(t,ef,k,width,cap,mode,head,fetch,expand);
    cout<<ix.cap<<","<<ix.degree<<","<<ef<<","<<query<<","<<k<<","<<mb<<","<<model.line<<","<<mode<<","<<width<<","<<reuse<<","<<cap<<","<<t.steps.size()<<","<<a.heads<<","<<a.tails<<","<<a.batches<<","<<a.forced<<","<<a.active<<","<<a.peak<<","<<a.stale;
    for(auto&r:model.stat)for(auto x:r)cout<<","<<x;
    cout<<"\n";
 }
};
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
 Solver model(ix);
 int k=param("SCHEME",4),mb=param("MIB",4),line=param("LINE",64);
 cout<<"n,m,ef,query,k,mb,line,mode,width,reuse,cap,pops,rows,refine,batches,forced,active,peak,stale";
 for(auto f:{"head","again","tail","adj","tag"})for(int level=0;level<4;level++)cout<<","<<f<<level;
 cout<<"\n";
 for(int i=5;i<argc;i++){
    int ef=atoi(argv[i]);ensure(ef>=keep,"ef");
    vector<Variant> runs;
    auto add=[&](int mode,int w,int re,int cap){runs.emplace_back(mode,w,re,size_t(cap),line,mb);};
    add(0,1,0,0);add(1,1,0,0);add(1,8,0,0);
    for(int t:{1,2,4,16})add(2,8,1,t*ef);
    add(2,8,0,2*ef);add(2,32,1,2*ef);
    add(2,1,1,ix.cap);
    int j=0;
    for(auto&q:ix.queries){
      auto t=model.exact(q,ef);
      for(auto& v:runs)v.run(ix,t,ef,j,k,mb);
      j++;
    }
    cout.flush();
 }
}
