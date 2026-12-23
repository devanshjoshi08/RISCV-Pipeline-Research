#include "../memory/v2reader.h"
#include "../memory/byteorder.hh"
#include "../frontier/cut/model.hh"
#include <bit>
#include <climits>
#include <deque>
#include <map>
#include <functional>
#include <algorithm>
#include <set>
#include <numeric>
using namespace std;
using W=uint64_t;
constexpr int n=1800000,warm=600000;
using HistoryKeys=array<unsigned,8>;
struct DistanceModel {
 struct Way{unsigned short tag=0;unsigned char distance=0,credit=0;bool valid=false;};
 Way table[8][128][4]{};
 vector<W> prior;
 void outcome(W token){prior.push_back(mix(token+17));}
 HistoryKeys keys(W pc)const{
   HistoryKeys key{};
   W sum=0,power=1;
   for(int bank=0,off=0;bank<8;bank++){
     int goal=bank?(1<<bank):0;
     while(off<goal&&off<int(prior.size())){
       sum+=prior[prior.size()-1-off]*power;
       power*=0x9e3779b97f4a7c15ULL;++off;
     }
     key[bank]=mix(pc^sum)&0x7fffff;
   }
   return key;
 }
 pair<int,Way*> lookup(const HistoryKeys&k){
   for(int i=7;i>=0;i--)for(auto&w:table[i][k[i]&127])if(w.valid&&w.tag==k[i]>>7)return {i,&w};
   return {-1,nullptr};
 }
 void observe(const HistoryKeys&k,int distance){
   auto [hit,w]=lookup(k);
   if(!w&&!distance)return;
   if(w&&w->distance==distance){if(w->credit<7)++w->credit;return;}
   if(w&&w->credit)--w->credit;
   for(int i=hit+1;i<8;i++){
      auto&set=table[i][k[i]&127];
      auto x=find_if(begin(set),end(set),[](auto &v){return !v.valid;});
      if(x==end(set))x=find_if(begin(set),end(set),[](auto&v){return !v.credit;});
      if(x==end(set)){
         if(i==hit+1)for(auto&e:set)--e.credit;
         continue;
      }
      assert(0<=distance&&distance<=114);
      *x={static_cast<unsigned short>(k[i]>>7),static_cast<unsigned char>(distance),static_cast<unsigned char>(distance?6:2),true};
      break;
   }
 }
};
struct Raw{
 int first=0,limit=0,store=0;
 uint8_t branch=NONE;
 bool taken=false,load=false;
};
struct Write {
 int seq=0,reg[4]{},producer[4]{};
 unsigned variant=0;
 bool stack=false,vector=false;
};
struct Stream {
 vector<Raw> m=vector<Raw>(n+1);
 vector<Write> writes=vector<Write>(1);
 vector<int> src;
 Stream(const char*file,const cut::Graph&g,const unordered_map<W,unsigned>&valid){
   unordered_map<W,int> memory;
   int def[256]{};
   int count=V2Reader(file).scan(n,[&](int i,const V2&v){
     auto&a=m[i];
     assert(v.pc==g.recs[i].pc);
     assert(!v.sto[1]&&!v.ld[1]&&!v.ld[2]&&!v.ld[3]);
     if(v.br){a.branch=v.branch_type;a.taken=v.taken;}
     if(v.ld[0]){
       assert(v.lsize[0]>0);a.load=true;a.first=int(src.size());
       for(int b=0;b<v.lsize[0];b++){
         auto x=memory.find(v.ld[0]+b);if(x==memory.end())continue;
         if(find(src.begin()+a.first,src.end(),x->second)==src.end())src.push_back(x->second);
       }
       a.limit=int(src.size());
     }
     bool nonstack=false;
     for(auto r:v.src)if(r&&r!=6&&r!=25&&r!=26)nonstack=true;
     if(v.sto[0]){
        Write z;z.seq=i;
        int j=0,k=0;bool sp=false,vec=false,other=false;
        for(int r:v.src)if(r&&r!=26){
          sp|=(r==6);vec|=(r>32);other|=(r<3||(r>18&&r<=32));
          z.reg[j]=r;z.producer[j++]=def[r];
          if(def[r]){assert(g.recs[i].producer[k]==def[r]);++k;}
        }
        assert(k==g.recs[i].parents);
        z.stack=sp&&v.ssize[0]==8&&((v.dst[0]==6&&!v.dst[1])||(v.br&&(a.branch==CALL||a.branch==ICALL)));
        z.vector=vec&&!other&&!v.ld[0]&&!v.br&&!v.dst[0]&&!v.dst[1];
        if(auto it=valid.find(v.pc);it!=valid.end())z.variant=it->second;
        a.store=int(writes.size());writes.push_back(z);
        assert(v.ssize[0]>0);
        for(int b=0;b<v.ssize[0];b++)memory[v.sto[0]+b]=a.store;
     }
     for(int r:v.dst)if(r&&r!=26){
        if(r==6&&(v.br||v.ld[0]||v.sto[0]||!nonstack))continue;
        def[r]=i;
     }
   });
   assert(count==n);
 }
};
struct Window {
 vector<cut::Time> t=vector<cut::Time>(n+1);
 vector<int> opening=vector<int>(n+1);
 int held=0,peak=0,peakready=0,pressure=0;long long delay=0;
 Window(const cut::Graph&g,const Stream&in,int depth,int drain){
   deque<int> release;int at=1;
   for(int i=1;i<=n;i++){
     auto&r=g.recs[i];auto&v=t[i];
     int ren=t[i-1].ren;
     if(i>6)ren=max(ren,t[i-6].ren+1);
     if(i>384)ren=max(ren,t[i-384].ret+1);
     if(g.recs[i-1].miss)ren=max(ren,t[i-1].done+10);
     int j=in.m[i].store;
     if(j&&depth&&j>depth&&release[j-1-depth]>=ren){
       if(i>warm){held++;delay+=release[j-1-depth]+1-ren;}
       ren=release[j-1-depth]+1;
     }
     int ready=ren+2;
     for(int k=0;k<r.parents;k++)ready=max(ready,t[r.producer[k]].done);
     int done=ready+r.lat;
     if(r.store)done=max(done,t[r.store].done+1);
     for(int f=r.fill,d=r.fillDelay;f;){
       done=max(done,t[f].done+d);
       if(!d)break;
       auto&x=g.recs[f];d=x.rfoDelay;f=x.rfoSource;
     }
     int ret=max(done,t[i-1].ret);if(i>6)ret=max(ret,t[i-6].ret+1);
     opening[i]=ready;v={ren,done,ret};
     if(depth==0){auto&b=g.times[i];assert(b.done==done&&b.ren==ren&&b.ret==ret);}
     if(j){
        int leave=ret;if(drain&&j>drain)leave=max(leave,release[j-1-drain]+1);
        release.push_back(leave);assert(j==int(release.size()));
     }
     while(at<=int(release.size())&&release[at-1]<ren)++at;
     int occ=int(release.size())-at+1;
     peak=max(peak,occ);
     if(i>warm){peakready=max(peakready,occ);if(occ>114)pressure++;}
     assert(!depth||occ<=depth);
   }
 }
};
struct Vote {int i,writer,path;};
struct Trial {
 struct Update{int stop,target;W pc,producer;HistoryKeys keys;};
 vector<Vote> votes;
 int loads=0,aliases=0,out=0,wsel=0,perr=0,psel=0,werr=0,other=0;
 Trial(const cut::Graph&g,const Stream&m,const Window&z){
   deque<Update> pending;DistanceModel predictor;
   unordered_map<W,W> lastLabel;
   unordered_map<W,int> newest;
   int stores=0;
   for(int i=1;i<=n;++i){
     auto&r=m.m[i];W pc=g.recs[i].pc;
     if(r.load){
       int t=z.t[i].ren;
       while(!pending.empty()&&pending.front().stop<t){
          auto u=pending.front();pending.pop_front();
          lastLabel[u.pc]=u.producer;predictor.observe(u.keys,u.target);
       }
       auto keys=predictor.keys(pc);auto*w=predictor.lookup(keys).second;
       int writer=newest[lastLabel[pc]];
       int path=w&&w->distance&&w->distance<=stores?stores+1-w->distance:0;
       auto resident=[&](int j){return j&&z.t[m.writes[j].seq].ret>=t;};
       auto live=[&](int j){return resident(j)&&stores-j<114;};
       if(!live(writer))writer=0;
       if(!live(path))path=0;
       int truth=0;
       for(int k=r.first;k<r.limit;++k)truth=max(truth,m.src[k]);
       if(i>warm&&resident(truth)&&!live(truth))++out;
       int target=live(truth)?truth:0;
       pending.push_back(Update{z.t[i].ret,target?stores+1-target:0,pc,target?g.recs[m.writes[target].seq].pc:0,keys});
       if(i>warm){
         loads++;aliases+=target!=0;wsel+=writer!=0;psel+=path!=0;werr+=writer!=target;perr+=path!=target;
         int ready=z.opening[i];
         bool active=z.opening[m.writes[path].seq]>ready||z.opening[m.writes[writer].seq]>ready;
         for(int k=r.first;k<r.limit;k++)active|=z.opening[m.writes[m.src[k]].seq]>ready;
         if(active)votes.push_back({i,writer,path});
         else other++;
       }
     }
     if(r.store){assert(++stores==r.store);newest[pc]=stores;}
     if(r.branch==COND)predictor.outcome(r.taken);
     else if(i<n&&(r.branch==IJMP||r.branch==ICALL||r.branch==RET))predictor.outcome(2+(mix(g.recs[i+1].pc>>2)&31));
   }
 }
};
using Metric=array<long long,12>;
struct Score {
  struct Dependency {int var=-1;int base=0;int avail[8]{};};
  struct Variables {W pc;int choices,current=0,parent=0;};
  vector<Dependency> ds;
  vector<Variables> vars;
  vector<vector<int>> uses;
  Metric low{},high{};
  int components=0,biggest=0,nvars=0,considered=0;
  int root(int j){return vars[j].parent==j?j:vars[j].parent=root(vars[j].parent);}
  void combine(int a,int b){int x=root(a),y=root(b);if(x!=y)vars[max(x,y)].parent=min(x,y);}
  Score(const cut::Graph&g,const Stream&m,const Window&z,const Trial&trial,int mode):ds(m.writes.size()){
    map<W,int> pcn;
    for(int j=1;j<int(m.writes.size());j++){
      auto&w=m.writes[j];auto&d=ds[j];int i=w.seq;
      int start=z.t[i].ren+2;d.base=z.opening[i];
      if(!mode)continue;
      if(mode==4){
        if(w.stack){
          int sp=start;
          for(int k=0;k<4;k++)if(w.reg[k]==6)sp=max(sp,z.t[w.producer[k]].done);
          if(sp==start)d.base=start;
        }
        if(w.vector){
          d.base=start;
          for(int k=0;k<4;++k)if(3<=w.reg[k]&&w.reg[k]<=18)d.base=max(d.base,z.t[w.producer[k]].done);
        }
      }
      if(!w.variant)continue;
      int lo=INT_MAX,hi=0;
      for(int mask=0;mask<8;mask++)if((w.variant>>mask)&1){
        int ready=start;
        for(int k=0;k<3;k++)if(mask&(1<<k))ready=max(ready,z.t[w.producer[k]].done);
        d.avail[mask]=ready;lo=min(lo,ready);hi=max(hi,ready);
      }
      assert(hi<=z.opening[i]);
      d.base=hi;
      if(lo!=hi){
        W pc=g.recs[i].pc;auto [it,first]=pcn.emplace(pc,int(vars.size()));d.var=it->second;
        if(first)vars.push_back({pc,int(w.variant),int(countr_zero(w.variant)),d.var});
        assert(vars[d.var].choices==int(w.variant));
      }
    }
    auto measurement=[&](int index)->Metric{
      auto&v=trial.votes[index];auto&l=m.m[v.i];int issue=z.opening[v.i];
      auto lag=[&](int j){
        auto&t=ds[j];int x=t.var<0?t.base:t.avail[vars[t.var].current];
        return max(0,x-issue);
      };
      int required=0;
      for(int k=l.first;k<l.limit;k++)required=max(required,lag(m.src[k]));
      int w=lag(v.writer),p=lag(v.path);
      Metric r{w<required,w+3<required,max(0,w-required),w,p<required,p+3<required,max(0,p-required),p};
      for(int j=0;j<4;j++)r[8+j]=r[4+j]-r[j];
      return r;
    };
    auto add=[](auto&a,const auto&b){for(size_t k=0;k<a.size();k++)a[k]+=b[k];};
    uses.resize(trial.votes.size());
    for(int x=0;x<int(trial.votes.size());x++){
       auto&v=trial.votes[x];auto&l=m.m[v.i];auto&ids=uses[x];
       auto visit=[&](int j){
          auto&d=ds[j];
          if(d.base<=z.opening[v.i]||d.var<0)return;
          if(find(ids.begin(),ids.end(),d.var)==ids.end()){
             if(!ids.empty())combine(ids[0],d.var);
             ids.push_back(d.var);
          }
       };
       visit(v.writer);visit(v.path);
       for(int k=l.first;k<l.limit;k++)visit(m.src[k]);
       if(ids.empty()){auto value=measurement(x);add(low,value);add(high,value);}
    }
    map<int,vector<int>> partition;
    map<int,set<int>> used;
    for(int k=0;k<int(uses.size());++k)if(!uses[k].empty()){
       int id=root(uses[k][0]);partition[id].push_back(k);
       used[id].insert(uses[k].begin(),uses[k].end());
    }
    for(auto&[id,group]:partition){
       vector<int> subset(used[id].begin(),used[id].end());
       components++;biggest=max(biggest,int(subset.size()));nvars+=int(subset.size());
       Metric minimum,maximum;minimum.fill(LLONG_MAX);maximum.fill(LLONG_MIN);
       function<void(unsigned)> rec=[&](unsigned k){
         if(k<subset.size()){
            Variables&v=vars[subset[k]];
            for(int j=0;j<8;j++)if(v.choices&(1<<j)){v.current=j;rec(k+1);}
            return;
         }
         ++considered;assert(considered<=1000000);
         Metric value{};
         for(int index:group)add(value,measurement(index));
         for(int f=0;f<12;f++){minimum[f]=min(minimum[f],value[f]);maximum[f]=max(maximum[f],value[f]);}
       };
       rec(0);add(low,minimum);add(high,maximum);
       if(minimum[8]!=maximum[8]){
          cerr<<"COMP "<<mode<<" "<<group.size()<<" "<<minimum[8]<<" "<<maximum[8]<<" "<<minimum[9]<<" "<<maximum[9];
          for(auto j:subset)cerr<<" "<<hex<<vars[j].pc<<":"<<vars[j].choices<<dec;
          cerr<<"\n";
       }
    }
  }
};
int main(int argc,char**argv){
  assert(argc==2);const char*file=argv[1];
  cut::Graph g(n,384,6,10,2);g.read(file,true,false);
  unordered_map<W,unsigned> valid;
  {
     roles::Proof proof(file,n);roles::filter(proof);
     roles::ByteOrders domain(proof,file,n);domain.solve(4);domain.select(1);
     for(auto pc:proof.pc){auto r=proof.get(pc,false,0);if(r.valid)valid.emplace(pc,r.possible);}
  }
  Stream in(file,g,valid);
  cout<<"sq,drain,role,full,stall,peak,over,cycles,loads,aliases,outside,writer_sel,path_sel,writer_wrong,path_wrong,active,variables,components,biggest,tests";
  for(auto name:{"writer","path","delta"})for(auto f:{"late","after","extra","wait"})cout<<","<<name<<"_"<<f<<"_lo,"<<name<<"_"<<f<<"_hi";
  cout<<endl;
  for(auto [depth,drain]:vector<pair<int,int>>{{0,0},{114,0},{114,2},{96,0},{64,0},{64,2}}){
    Window z(g,in,depth,drain);Trial predictor(g,in,z);
    cerr<<"SQ "<<depth<<" "<<drain<<"\n";
    for(int mode:{0,4,14}){
      Score score(g,in,z,predictor,mode);
      cout<<depth<<","<<drain<<","<<mode<<","<<z.held<<","<<z.delay<<","<<z.peakready<<","<<z.pressure<<","<<z.t[n].ret-z.t[warm].ret<<","<<predictor.loads<<","<<predictor.aliases<<","<<predictor.out<<","<<predictor.wsel<<","<<predictor.psel<<","<<predictor.werr<<","<<predictor.perr<<","<<predictor.votes.size()<<","<<score.nvars<<","<<score.components<<","<<score.biggest<<","<<score.considered;
      for(int f=0;f<12;f++)cout<<","<<score.low[f]<<","<<score.high[f];
      cout<<endl;
    }
  }
}
