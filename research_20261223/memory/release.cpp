// Allow arbitrary dynamic address-ready times for loads, conditional on fixed issue graph.
// Event cost differences are monotone in load readiness for fixed predictor and true addresses.
#include "mdpcover.hh"
using namespace std;
struct LoadBounds {
   struct Time {int lo=0,hi=0,all=0;bool admissible=false;};
   vector<Time> times;
   int eligible=0,bad=0,shorter=0;
   vector<pair<int,roles::Trial>> rmw;
   LoadBounds(Graph&g,roles::Proof&p,const char*file):times(g.n+1){
      struct Event {
         int i;U addr;array<int,3> names{},available{};
      };
      unordered_map<U,vector<Event>> forms;unordered_map<U,U> shapes;unordered_map<U,bool> skip;
      v2::Stream f(file);int names[256];iota(names,names+256,1);int version[256]{};
      for(int i=1;i<=g.n;i++){
         auto&r=f.next();auto&z=g.recs[i];auto&loc=times[i];
         if(r.address(0)){
            loc.lo=loc.hi=loc.all=g.times[i].ren+2;
            for(int j=0;j<z.parents;j++)loc.all=max(loc.all,g.times[z.producer[j]].done);
            loc.hi=loc.all;
            auto form=roles::Form(r);U pc=r.pc();
            bool same=getenv("READ_WRITE")&&r.address(4)==r.address(0)&&r.size(4)==r.size(0);
            bool valid=(!r.address(4)||same)&&!r.bytes[8]&&!form.ip&&form.count>0&&form.count<=3&&!roles::duplicate(form.key);
            for(int j=0;j<form.count;j++)valid&=form.src[j]>=3&&form.src[j]<=18;
            if(!valid||(shapes.count(pc)&&shapes[pc]!=form.key))skip[pc]=true;
            if(!skip[pc]){
               shapes[pc]=form.key;Event e{i,r.address(0)};
               int index=0;
               for(int j=0;j<form.count;j++){
                  int reg=form.src[j];e.names[j]=names[reg];
                  if(int writer=version[reg]){
                     assert(writer==z.producer[index++]);
                     e.available[j]=g.times[writer].done;
                  }
               }
               assert(index==z.parents);forms[pc].push_back(e);
            }
         }
         bool other=false;
         for(int k=12;k<16;k++)if(r.bytes[k]&&r.bytes[k]!=6&&r.bytes[k]!=25&&r.bytes[k]!=26)other=true;
         for(int k=10;k<12;k++)if(int reg=r.bytes[k]){
             names[reg]=256+2*i+k-10;
             if(reg==6&&(r.bytes[8]||r.address(0)||r.address(4)||!other))continue;
             if(reg!=26)version[reg]=i;
         }
      }
      for(auto&[pc,rows]:forms){
         if(skip[pc])continue;eligible+=rows.size();
         int count=0;for(int x:rows.front().names)count+=x!=0;
         roles::Trial t;t.build(count,false);
         t.free.erase(remove_if(t.free.begin(),t.free.end(),[](auto&q){return q.from!=3;}),t.free.end());
         for(size_t j=1;j<rows.size();j++){
            auto&x=rows[j];auto&y=rows[j-1];array<roles::Diff,3> deltas;
            for(int k=0;k<count;k++)deltas[k]=p.compare(x.names[k],y.names[k],true);
            t.apply(deltas,roles::H(x.addr-y.addr),0,true);
         }
         roles::Result possible(t,count,false,0);
         if(!possible.valid){bad+=rows.size();continue;}
         if(getenv("READ_WRITE")&&p.state.table.count(pc)&&p.index.count(pc)){
            auto&f=p.state.table[pc];
            if(f.seen==int(rows.size())&&!f.simple&&f.count==count)rmw.emplace_back(p.index.at(pc),t);
         }
         for(auto&e:rows){
           auto&loc=times[e.i];int x=INT_MAX,y=0;
           for(int m=0;m<8;m++)if(possible.possible&(1<<m)){
               int a=loc.lo;for(int k=0;k<count;k++)if(m&(1<<k))a=max(a,e.available[k]);
               x=min(x,a);y=max(y,a);
           }
           assert(x>=loc.lo&&x<=y&&y<=loc.all);
           loc.lo=x;loc.hi=y;loc.admissible=true;shorter+=x<loc.all;
         }
      }
   }
};
struct Aggregate {
  Evaluate& e;
  vector<array<Sum,8>> unary;
  Sum score;
  int unknown=0,multi=0;
  Aggregate(Evaluate&e):e(e),unary(e.vars.size()){}
  void finish(){
      for(size_t i=0;i<e.vars.size();i++)for(size_t j=0;j<score.lo.size();j++){
         S low=LLONG_MAX,high=LLONG_MIN;
         for(int m:e.vars[i].valid){
            auto&x=unary[i][m];low=min(low,x.lo[j]);high=max(high,x.hi[j]);
         }
         score.lo[j]+=low;score.hi[j]+=high;
      }
  }
  void row(Vote&v,int begin,int end){
      assert(begin<=end);unknown+=begin<end;
      int orig=v.issue;
      vector<int> ids;
      auto collect=[&](int p){
         auto&t=e.stamps[p];int q=t.pc;
         if(q>=0&&t.base>begin&&find(ids.begin(),ids.end(),q)==ids.end())ids.push_back(q);
      };
      for(int j:v.choice)collect(j);for(int j:v.truth)collect(j);
      Sum one;one.lo.fill(LLONG_MAX);one.hi.fill(LLONG_MIN);
      // Path minus writer late = [need > issue] * ([need > path] - [need > writer]).
      // Excess wait differences are differences of rectified lines with common slope.
      auto costs=[&](Sum&out,bool sum){
         v.issue=begin;auto a=e.evaluate(v);
         v.issue=end;auto b=begin==end?a:e.evaluate(v);
         for(size_t i=0;i<a.size();i++){
             S lo=min(a[i],b[i]),hi=max(a[i],b[i]);
             if(sum){out.lo[i]+=lo;out.hi[i]+=hi;}
             else {out.lo[i]=min(out.lo[i],lo);out.hi[i]=max(out.hi[i],hi);}
         }
      };
      if(ids.empty())costs(score,true);
      else if(ids.size()==1){
         int d=ids.front();
         for(int m:e.vars[d].valid){e.vars[d].which=m;costs(unary[d][m],true);}
      }else{
         multi++;int count=1;for(int d:ids){assert(count<=8192);count*=int(e.vars[d].valid.size());}
         assert(count<=8192);
         auto expand=[&](auto&&self,int at)->void{
             if(at==int(ids.size())){costs(one,false);return;}
             int x=ids[at];for(int m:e.vars[x].valid){e.vars[x].which=m;self(self,at+1);}
         };
         expand(expand,0);Evaluate::add(score.lo,one.lo);Evaluate::add(score.hi,one.hi);
      }
      v.issue=orig;
  }
};
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>384&&n>warm&&getenv("SP_ENGINE")&&atoi(getenv("SP_ENGINE"))==1);
  Graph g(n,384,6,10,2);g.read(argv[1],true,false);
  Replay raw(g,warm);raw.ingest(argv[1]);Hazard h(g,raw,argv[1]);Predict pred(g,raw,h,true);
  roles::Proof p(argv[1],n);roles::filter(p);roles::ByteOrders orders(p,argv[1],n);orders.solve(4);
  LoadBounds bounds(g,p,argv[1]);
  if(getenv("SITES")){
     struct Info{int count=0,diff=0,rmw=0,width=0;U form=0,pc=0;int branch=0;};
     unordered_map<U,Info> sites;
     for(auto&v:pred.rows){
        auto&t=bounds.times[v.i];if(t.admissible||t.all<=v.issue)continue;
        auto& u=sites[g.recs[v.i].pc];u.count++;u.diff+=v.choice[Writer]!=v.choice[Path];
     }
     v2::Stream in(argv[1]);
     for(int i=1;i<=n;i++){
         auto&r=in.next();auto u=sites.find(r.pc());if(u==sites.end())continue;
         auto&z=u->second;z.pc=r.pc();z.form=r.read(8,8);z.width=r.size(0);z.rmw=r.address(4)!=0;
         z.branch=r.bytes[120];
     }
     vector<Info> stats;for(auto&[p,z]:sites)stats.push_back(z);
     sort(stats.begin(),stats.end(),[](auto&a,auto&b){return pair(a.count,a.pc)>pair(b.count,b.pc);});
     for(auto& s:stats)cout<<hex<<s.pc<<","<<s.form<<dec<<","<<s.count<<","<<s.diff<<","<<s.width<<","<<s.rmw<<","<<s.branch<<endl;
     return 0;
  }
  vector<Vote> rows;swap(rows,pred.rows);
  for(int misc:{0,1})for(int mode:{0,4,5}){
      if(mode>=3)orders.select(mode-3);
      if(mode>0)for(auto& [id,choices]:bounds.rmw)p.result[id]=choices;
      Evaluate e(g,h,pred,p,mode,misc);
      for(int variant=0;variant<5;variant++){
         Aggregate z(e);
         for(auto&v:rows){
            auto&t=bounds.times[v.i];int lo=t.all,hi=t.all;
            if(variant==1)lo=v.issue;
            if(variant==2)lo=t.lo;
            if(variant==3&&t.admissible){lo=t.lo;hi=t.hi;}
            if(variant==4&&t.admissible)lo=t.lo;
            z.row(v,lo,hi);
         }
         z.finish();
         const char* names[]={"none","distance","writer","path","strict","latest","p-d","p-w","p-s"};
         for(int a:{0,2,3,7}){
            cout<<argv[2]<<","<<misc<<","<<mode<<","<<variant<<","<<names[a]<<","<<bounds.eligible<<","<<bounds.bad<<","<<bounds.shorter<<","<<z.unknown<<","<<z.multi;
            for(int k=0;k<metrics;k++)cout<<","<<z.score.lo[a*metrics+k]<<","<<z.score.hi[a*metrics+k];
            cout<<endl;
         }
      }
  }
}
