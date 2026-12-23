// For every earlier diagnostic's cross-PC matching pair, check whether global
// sequences, IMLI counts and local event rates also line up. Raw trace only.
#include "branch_io.h"
struct E{int n,rank,imli; u64 global;bool t;};
int main(int argc,char**argv){
 assert(argc==4);
 BranchInput in(argv[1],atoi(argv[2]),atoi(argv[3]));
 unordered_map<u64,vector<E>> events;
 unordered_map<u64,bool> back;
 int rank=0,imli=0;u64 global=0;
 for(auto&e:in.ctrl)if(e.type==COND){
   events[e.pc].push_back({e.n,rank,imli,global,e.taken});
   rank++;global=(global<<1)|e.taken;
   if(e.taken)back[e.pc]=e.target<e.pc;
   if(back[e.pc])imli=e.taken?min(255,imli+1):0;
 }
 unsigned long long src,dst;int n0,n1,len,inv;
 while(scanf("%llx %llx %d %d %d %d",&src,&dst,&n0,&n1,&len,&inv)==6){
   auto& a=events.at(src);auto&b=events.at(dst);
   auto idx=[](auto&q,int n){auto x=lower_bound(q.begin(),q.end(),n,[](auto&e,int n){return e.n<n;});assert(x!=q.end()&&x->n==n);return int(x-q.begin());};
   int i=idx(a,n0),j=idx(b,n1);assert(i>=64&&j>=64);
   int hi=0,lo=INT_MAX,ok=0,eq=0,near=0,it=0,rate=0,pace=0,overlap=0,dgap=0,mgap=0;
   int peak=INT_MIN,least=INT_MAX,changes=0;
   for(int k=-64;k<len;k++){
     auto &x=a.at(i+k),&y=b.at(j+k);
     assert(x.n+64<=y.n||k<0);
     bool good=(x.t^y.t)==inv;
     if(k<0){assert(good);continue;}
     if(!good){assert(k==len-1);continue;}
     ok++;lo=min(lo,y.n-x.n);hi=max(hi,y.n-x.n);
     int dif=popcount(x.global^y.global);
     eq+=dif==0||dif==64;near+=min(dif,64-dif)<=8;
     it+=x.imli==y.imli;
     bool aligned=y.rank-b[j+k-1].rank==x.rank-a[i+k-1].rank;
     rate+=aligned;
     pace+=y.n-b[j+k-1].n==x.n-a[i+k-1].n;
     overlap+=a[i+len-1].n>=y.n;
     peak=max(peak,y.rank-x.rank);least=min(least,y.rank-x.rank);
     dgap+=dif;
     changes+=!aligned;
     mgap+=x.t;
   }
   printf("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",ok,lo,hi,eq,near,it,rate,pace,overlap,least,peak,dgap,changes,mgap,a[i+len-1].n,b[j+len-1].n);
 }
}
