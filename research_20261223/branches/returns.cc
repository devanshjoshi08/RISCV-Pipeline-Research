#include "branch_io.h"
#include <unordered_set>
struct Path{u64 pc,next,start;u32 id;u8 kind,taken,broken,pad;};
static_assert(sizeof(Path)==32);
using I=long long;
struct Stats{
 I n=0,c16=0,c32=0,c64=0,c128=0,full=0,valid32=0,last=0,repair=0,keep=0;
 I kt=0,priv=0,broken=0,clean=0,r32=0,prior_hit=0,prior_any=0,prior_private=0;
 I stable=0,rank16=0,rank64=0,rank_more=0,absent=0,unseen=0,lastboth=0;
};
struct Circular{
 vector<u64> slots;
 int head=0,n=0;
 Circular(int k):slots(k){}
 void push(u64 pc){
   slots[head]=pc;head=(head+1)%slots.size();
   n=min<int>(n+1,slots.size());
 }
 u64 pop(){
   n=max(0,n-1);
   head=(head+slots.size()-1)%slots.size();return slots[head];
 }
};
struct Repair{
 vector<u64> v;
 void push(u64 pc){v.push_back(pc);if(v.size()>128)v.erase(v.begin());}
};
struct RetSite{
 u64 last=0,stable=0;bool many=false;
 I n=0,err=0;
};
int main(int argc,char**argv){
 assert(argc==4);int limit=atoi(argv[3]);bool arm=atoi(argv[2])==0;
 vector<Path> path;
 if(!arm){
   ifstream f(argv[1],ios::binary|ios::ate);assert(f);
   path.resize(f.tellg()/sizeof(Path));f.seekg(0);f.read((char*)path.data(),path.size()*sizeof(Path));assert(f);
 }else{
   BranchInput b(argv[1],0,limit);
   for(auto&e:b.ctrl)path.push_back({e.pc,e.target,0,u32(e.n),u8(e.type),e.taken,0,0});
 }
 const int warm=limit/3;
 auto legal=[&](u64 target,u64 pc){return pc&&(arm?target==pc+4:target>pc&&target-pc<=15);};
 auto rank=[&](u64 target,const vector<u64>&v){
    for(int d=1;d<=min<int>(v.size(),512);d++)if(legal(target,v[v.size()-d]))return d;
    return 0;
 };
 Circular c16(16),c32(32),c64(64),c128(128);
 vector<u64> full;
 Repair r[2];
 unordered_set<u64> seen;
 unordered_map<u64,RetSite> sites;
 int latest=-9999;Stats s;
 for(auto&e:path){
   if(e.broken||((e.pc^e.next)>>63))latest=e.id;
   if(e.kind==CALL||e.kind==ICALL){
       auto pc=e.pc;seen.insert(pc);full.push_back(pc);
       c16.push(pc);c32.push(pc);c64.push(pc);c128.push(pc);r[0].push(pc);r[1].push(pc);continue;
   }
   if(e.kind!=RET)continue;
   bool empty=!c32.n;
   u64 p16=c16.pop(),p32=c32.pop(),p64=c64.pop(),p128=c128.pop();
   bool wrong=!legal(e.next,p32);
   auto&site=sites[e.pc];
   int idx0=rank(e.next,r[0].v),idx1=rank(e.next,r[1].v);
   if(e.id>=warm&&e.id<u32(limit)){
     s.n++;site.n++;site.err+=wrong;
     s.c16+=!legal(e.next,p16);s.c32+=wrong;s.c64+=!legal(e.next,p64);s.c128+=!legal(e.next,p128);
     s.full+=full.empty()||!legal(e.next,full.back());s.valid32+=empty||wrong;
     s.repair+=idx0!=1;s.keep+=idx1!=1;s.last+=site.last!=e.next;
     s.kt+=e.pc>>63;s.lastboth+=wrong&&site.last!=e.next;
     if(wrong){
       s.priv+=e.pc>>63;
       s.broken+=int(e.id)-latest<512;
       s.clean+=!(e.pc>>63)&&int(e.id)-latest>=512;
       int index=rank(e.next,full);
       s.rank16+=index>1&&index<=16;s.rank64+=index>16&&index<=64;s.rank_more+=index>64;s.absent+=!index;
       s.r32+=index==1;
       bool any=false;
       for(int i=arm?4:1;i<=(arm?4:15);i++)any|=seen.count(e.next-i);
       s.unseen+=!any;
       s.prior_hit+=site.last==e.next;
       s.prior_any+=site.last!=0;
       s.prior_private+=site.last&&site.last==e.next&&!site.many;
     }
   }
   if(!full.empty())full.pop_back();
   for(int i=0;i<2;i++){
      auto&v=r[i].v;int n=i?idx1:idx0;
      if(n)v.resize(v.size()-n);else if(!i&&!v.empty())v.pop_back();
   }
   site.many|=site.last&&site.last!=e.next;site.last=e.next;
 }
 for(auto&[pc,site]:sites)if(!site.many)s.stable+=site.err;
 bool comma=false;
 for(auto v:{s.n,s.c16,s.c32,s.c64,s.c128,s.full,s.valid32,s.last,s.repair,s.keep,s.kt,s.priv,s.broken,s.clean,s.r32,s.prior_hit,s.prior_any,s.prior_private,s.stable,s.rank16,s.rank64,s.rank_more,s.absent,s.unseen,s.lastboth}){
   if(comma)cout<<',';comma=true;cout<<v;
 }
 cout<<'\n';
}
