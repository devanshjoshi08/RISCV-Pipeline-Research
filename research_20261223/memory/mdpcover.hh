#pragma once
// Frozen issue opportunity, commit-delayed feedback. No recovery or timing feedback.
#include "hazard.hh"
#include "path_mdp.h"
#include "byteorder.hh"
using namespace std;
enum Algorithm {None,Distance,Writer,Path,Strict,TrueLatest,Algorithms};
struct Vote {
   int i=0,issue=0;
   array<int,Algorithms> choice{};
   vector<int> truth;
};
struct Predict {
   struct PC {int distance=0;U source=0;};
   struct Feedback {int finish=0;U pc=0;PC actual;MDP::Pred path;};
   vector<Vote> rows;
   long long loads=0,outside=0,aliases=0,selected[Algorithms]{},wrong[Algorithms]{};
   Predict(Graph&g,Replay&raw,Hazard&h,bool early=false){
       MDP mdp;History history;unordered_map<U,PC> previous;deque<Feedback> queue;
       vector<int> order(1),rank(g.n+1);unordered_map<U,int> last;
       for(int i=1;i<=g.n;i++){
          auto&r=g.recs[i];auto&m=raw.m[i];auto&z=h.slots[i];int ren=g.times[i].ren;
          if(m.read){
             while(!queue.empty()&&queue.front().finish<ren){
                auto& p=queue.front();mdp.update(p.path,p.actual.distance,false);
                previous[p.pc]=p.actual;queue.pop_front();
             }
             auto current=previous[r.pc];auto p=mdp.read(r.pc,history);
             int count=int(order.size())-1;
             auto live=[&](int j){return j&&g.times[j].ret>=ren&&count-rank[j]<114;};
             auto by=[&](int d){int j=(d&&d<=count)?order[count+1-d]:0;return live(j)?j:0;};
             int writer=current.source?last[current.source]:0;if(!live(writer))writer=0;
             int actual=0;for(int k=m.begin;k<m.limit;k++)actual=max(actual,raw.producers[k]);
             if(i>raw.warm)outside+=actual&&g.times[actual].ret>=ren&&!live(actual);
             if(!live(actual))actual=0;
             PC label{actual?count+1-rank[actual]:0,actual?g.recs[actual].pc:0};
             queue.push_back({g.times[i].ret,r.pc,label,p});
             if(i>raw.warm){
                loads++;aliases+=actual!=0;
                Vote v;v.i=i;v.issue=ren+2;
                if(!early)for(int k=0;k<r.parents;k++)v.issue=max(v.issue,g.times[r.producer[k]].done);
                v.choice={0,by(current.distance),writer,by(p.dist),p.use>=6?by(p.dist):0,actual};
                bool active=false;
                for(int a=0;a<Algorithms;a++){
                   int j=v.choice[a];selected[a]+=j!=0;wrong[a]+=j!=actual;
                   active|=j&&h.slots[j].address[All]>v.issue;
                }
                for(int k=m.begin;k<m.limit;k++)if(int j=raw.producers[k];h.slots[j].address[All]>v.issue){
                   active=true;v.truth.push_back(j);
                }
                if(active)rows.push_back(std::move(v));
             }
          }
          if(m.write){rank[i]=int(order.size());order.push_back(i);last[r.pc]=i;}
          if(z.branch==COND)history.push(z.taken);
          if((z.branch==IJMP||z.branch==RET||z.branch==ICALL)&&i<g.n)history.push(2+(mix(g.recs[i+1].pc>>2)&31));
       }
   }
};
using S=long long;
constexpr int comparisons=Algorithms+3,metrics=4;
using Score=array<S,comparisons*metrics>;
struct Sum {Score lo{},hi{};};
struct Choices {
  vector<int> valid; // List of allowed masks in this one-PC problem.
  int which=0;
};
struct Term {
  int base=0;
  int mask[8]{};
  int pc=-1;
  int wait(const vector<Choices>& vars)const{return pc<0?base:mask[vars[pc].which];}
};
struct Evaluate {
   Graph&g;Hazard&h;Predict& pred;roles::Proof&p;
   vector<Choices> vars;
   vector<Term> stamps;
   vector<array<Score,8>> unary;
   Sum score;
   int single=0,multi=0,hard=0;
   Evaluate(Graph&g,Hazard&h,Predict&pred,roles::Proof&p,int mode,bool misc=true):g(g),h(h),pred(pred),p(p),stamps(g.n+1){
      unordered_map<U,int> domain;
      for(int i=1;i<=g.n;i++)if(h.raw.m[i].write){
         auto&z=h.slots[i];auto&t=stamps[i];t.base=z.address[All];
         if(!mode)continue;
         if(misc&&z.stackAny)t.base=z.address[Best];
         if(misc&&z.vector)t.base=z.address[Vector];
         if(mode==1)continue;
         U pc=g.recs[i].pc;
         if(mode==2){t.base=min(t.base,z.address[LastMixed]);continue;}
         auto [it,add]=domain.try_emplace(pc,-1);
         if(add){
            auto r=p.get(pc,false,0);
            if(r.valid){
               it->second=int(vars.size());vars.push_back({});
               for(int m=0;m<8;m++)if(r.possible&(1<<m))vars.back().valid.push_back(m);
            }
         }
         int d=it->second;if(d<0)continue;
         int lo=INT_MAX,hi=0;
         for(int mask:vars[d].valid){
             int start=z.address[Best];
             for(int j=0;j<3;j++)if(mask&(1<<j))start=max(start,z.ready[j]);
             lo=min(lo,start);hi=max(hi,start);t.mask[mask]=start;
         }
         if(lo==hi)t.base=lo;
         else t.pc=d;
      }
      unary.resize(vars.size());
      for(auto& row:pred.rows)aggregate(row);
      for(size_t i=0;i<vars.size();i++){
          for(size_t j=0;j<score.lo.size();j++){
             S low=LLONG_MAX,high=LLONG_MIN;
             for(auto m:vars[i].valid){auto x=unary[i][m][j];low=min(low,x);high=max(high,x);}
             score.lo[j]+=low;score.hi[j]+=high;
          }
      }
   }
   Score evaluate(const Vote& v)const{
       Score r{};
       int need=0;
       for(int j:v.truth)need=max(need,stamps[j].wait(vars)-v.issue);
       for(int a=0;a<Algorithms;a++){
          int wait=max(0,stamps[v.choice[a]].wait(vars)-v.issue);
          r[a*metrics]=need>wait;
          r[a*metrics+1]=need>wait+3;
          r[a*metrics+2]=max(0,wait-need);
          r[a*metrics+3]=wait;
       }
       for(int a=0;a<3;a++)for(int k=0;k<metrics;k++){
          int b=a==0?Distance:a==1?Writer:Strict;
          r[(Algorithms+a)*metrics+k]=r[Path*metrics+k]-r[b*metrics+k];
       }
       return r;
   }
   static void add(Score&a,const Score&b){for(size_t j=0;j<a.size();j++)a[j]+=b[j];}
   void aggregate(const Vote&v){
       vector<int> ids;
       auto use=[&](int j){
          int x=stamps[j].pc;
          if(x>=0&&stamps[j].base>v.issue&&find(ids.begin(),ids.end(),x)==ids.end())ids.push_back(x);
       };
       for(int j:v.choice)use(j);for(int j:v.truth)use(j);
       if(ids.empty()){auto r=evaluate(v);add(score.lo,r);add(score.hi,r);return;}
       if(ids.size()==1){
          int d=ids.front();single++;
          for(int m:vars[d].valid){vars[d].which=m;add(unary[d][m],evaluate(v));}
          return;
       }
       multi++;
       Sum one;one.lo.fill(LLONG_MAX);one.hi.fill(LLONG_MIN);
       int combinations=1;
       for(int d:ids){if(combinations>4096)break;combinations*=int(vars[d].valid.size());}
       if(combinations>4096){
          hard++;int delay=0;
          for(int j:v.choice)delay=max(delay,stamps[j].base-v.issue);
          for(int a=0;a<comparisons;a++)for(int k=0;k<metrics;k++){
             S cap=k<=1?1:delay;one.lo[a*metrics+k]=a>=Algorithms?-cap:0;
             one.hi[a*metrics+k]=cap;
          }
       }else{
          auto expand=[&](auto&&self,int at)->void{
             if(at==int(ids.size())){
                auto r=evaluate(v);
                for(size_t i=0;i<r.size();i++){one.lo[i]=min(one.lo[i],r[i]);one.hi[i]=max(one.hi[i],r[i]);}
                return;
             }
             int x=ids[at];for(int m:vars[x].valid){vars[x].which=m;self(self,at+1);}
          };
          expand(expand,0);
       }
       add(score.lo,one.lo);add(score.hi,one.hi);
   }
   void print(string id,int mode){
      const char* names[]={"none","distance","writer","path","strict","latest","p-d","p-w","p-s"};
      for(int a=0;a<comparisons;a++){
         cout<<id<<","<<mode<<","<<names[a]<<","<<pred.loads<<","<<pred.aliases<<","<<pred.outside<<","<<single<<","<<multi<<","<<hard
           <<","<<(a<Algorithms?pred.selected[a]:0)<<","<<(a<Algorithms?pred.wrong[a]:0);
         for(int k=0;k<metrics;k++)cout<<","<<score.lo[a*metrics+k]<<","<<score.hi[a*metrics+k];
         cout<<endl;
      }
   }
};
