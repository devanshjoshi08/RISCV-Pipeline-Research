#include "trace.hh"
#include <tuple>
enum Style {Fade,Prior,Rank,Two,Rare,Optimal,Immediate};
struct Rule{
  Style op;double fast,slow,k;string name;
};
vector<Rule> rules{{Fade,1,1,1,"d1"},{Fade,2,2,1,"d2"},{Fade,4,4,1,"d4"},{Fade,8,8,1,"d8"},{Fade,16,16,1,"d16"},{Fade,32,32,1,"d32"},{Prior,8,8,2,"p2"},{Prior,8,8,8,"p8"},{Rank,8,8,.5,"r50"},{Rank,8,8,1,"r100"},{Rank,4,4,.5,"q50"},{Two,1,16,.25,"dual25"},{Two,1,16,.5,"dual50"},{Two,1,16,.75,"dual75"},{Rare,1,16,.5,"novel"},{Optimal,1,1,1,"nearest"},{Immediate,8,8,1,"next"}};
struct Count{long rows=0,miss=0,setup=0,copies=0;};
struct State{
  int e,a;bool resident;
};
struct Cache{
  int cap,budget;Count c;
  vector<int> live;
  bool present[256]={};
  void tick(bool measure,const Path& r,const double* merit){
      int n=0;int extra[8];
      for(int e:r)if(!present[e])extra[n++]=e;
      if(measure){c.rows++;c.miss+=n;c.setup+=n>0;}
      auto better=[=](int a,int b){return merit[a]>merit[b]||(merit[a]==merit[b]&&a<b);};
      // Residents may stay without upload. Only missing current experts can enter.
      int targets=min(budget,n);
      if(targets<n)partial_sort(extra,extra+targets,extra+n,better);
      for(int i=0;i<targets;i++){
         int e=extra[i];
         if(live.size()<cap)live.push_back(e);
         else{
            auto j=max_element(live.begin(),live.end(),better);
            if(!better(e,*j))continue;
            present[*j]=0;*j=e;
         }
         present[e]=1;
      }
      if(measure)for(int i=0;i<targets;i++)c.copies+=present[extra[i]];
  }
};
struct Event{
 Path r;
 array<double,8> novelty;
 int next[8];
};
int main(int argc,char** argv){
 Data d(argv[1]);int L=d.L,E=d.E;
 vector<Sample*> fold[2];map<string,int> n;
 for(auto& p:d.cases)fold[n[p.task]++&1].push_back(&p);
 map<tuple<string,int,int,string,int>,Count> out;
 int stride=stoi(argv[2]);
 for(int test=0;test<2;test++){
    vector<double> prior(E*L);
    double length=0;
    for(auto p:fold[!test]){
       length+=p->n;
       for(int i=0;i<p->n*L;i++)for(int e:p->rows[i])prior[i%L*E+e]++;
    }
    for(double& v:prior)v/=length;
    for(auto p:fold[test])for(int l=0;l<L;l++){
      if((p->id+l)%stride)continue;
      vector<Event> ev(p->n);
      int nxt[256];fill_n(nxt,E,p->n+1);
      for(int t=p->n-1;t>=0;t--){
          auto& a=ev[t];a.r=p->rows[t*L+l];
          for(int j=0;j<8;j++){
             int e=a.r[j];a.next[j]=nxt[e];nxt[e]=t;
          }
      }
      double hist[256]={};int last[256]={};
      for(int t=0;t<p->n;t++){
         auto& a=ev[t];double s=0;
         for(int e:a.r)s+=exp2(-(t-last[e])/8.)*hist[e];
         for(int k=0;k<8;k++){
            int e=a.r[k];double local=exp2(-(t-last[e])/8.)*hist[e];
            a.novelty[k]=clamp((s-local)*E/672.,.1,2.0);
            hist[e]=local+1;last[e]=t;
         }
      }
      int warm=min(32,p->n/4);
      for(auto& u:rules){
          vector<Cache> caches;
          for(int c:{E/8,E/4,E/2})for(int b:{1,2,8})caches.push_back(Cache{c,b});
          double shortv[256]={},longv[256]={},merit[256]={};
          int follow[256]={};double fast=exp2(-1/u.fast),slow=exp2(-1/u.slow);
          for(int t=0;t<p->n;t++){
             for(int e=0;e<E;e++){shortv[e]*=fast;longv[e]*=slow;}
             auto& a=ev[t];
             for(int j=0;j<8;j++){
                int e=a.r[j];
                double w=u.op==Rank?1+u.k*(1-j/3.5):u.op==Rare?.5+.5*a.novelty[j]:1;
                shortv[e]+=w;longv[e]+=w;follow[e]=a.next[j];
             }
             for(int e=0;e<E;e++){
                merit[e]=shortv[e];
                if(u.op==Two||u.op==Rare)merit[e]=u.k*shortv[e]+(1-u.k)*longv[e];
                if(u.op==Prior)merit[e]+=u.k*prior[l*E+e];
                if(u.op==Optimal)merit[e]=-follow[e];
                if(u.op==Immediate&&follow[e]==t+1)merit[e]+=100;
             }
             for(auto& g:caches)g.tick(t>=warm,a.r,merit);
          }
          for(auto& g:caches){
            auto& c=out[{p->task,g.cap,g.budget,u.name,test}];
            c.rows+=g.c.rows;c.miss+=g.c.miss;c.setup+=g.c.setup;c.copies+=g.c.copies;
          }
      }
    }
 }
 cout<<"task,capacity,budget,rule,fold,rows,miss,setup,copies\n";
 for(auto& [k,c]:out){auto [task,cap,b,rule,id]=k;cout<<task<<','<<cap<<','<<b<<','<<rule<<','<<id<<','<<c.rows<<','<<c.miss<<','<<c.setup<<','<<c.copies<<'\n';}
}
