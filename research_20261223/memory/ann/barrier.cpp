#ifdef FASHION
#define BARRIERS
#include "blocked.cpp"
#else
#define BOUNDED
#include "lazy.cpp"
static constexpr int steps=2;
#endif
struct Envelope{
 int n;
 vector<vector<unsigned>> jobs;
 vector<unsigned> eager,full;
 unsigned total=0,all=0,group=0;
 Envelope(int count):n(count),jobs(n,vector<unsigned>(n+1)),eager(n),full(n){}
 template<class FN>
 void build(const Transcript&t,FN path){
   for(int j=0;j<n;j++){
     auto&r=t.steps[j];
     for(auto&p:r.discovered){
        Key low{0,p.value.second};
        int d=j+1;
        full[j]+=steps;all+=steps;
        for(int k=0;k<steps;k++){
           if(low<=r.after){eager[j]++;group++;}
           while(d<n&&t.steps[d].current<low)d++;
           if(d<n||low<=t.stop){jobs[j][d]++;total++;}
           auto x=path(p,k);
           ensure(x>=low.first,"nonmonotonic");
           low.first=x;
        }
        ensure(low==p.value,"missing score");
     }
   }
 }
 void solve(unsigned slots,int q,int ef){
   auto ceil=[&](unsigned x){return (x+slots-1)/slots;};
   vector<unsigned> prefix(n+1),counts(n);
   unsigned upper=0,e=0,now=0;
   for(int b=1;b<=n;b++){
      unsigned count=0;
      for(int a=b-1;a>=0;a--){
         counts[a]+=jobs[a][b];count+=counts[a];
         prefix[b]=max(prefix[b],prefix[a]+ceil(count));
      }
      upper+=ceil(full[b-1]);e+=ceil(eager[b-1]);now+=ceil(jobs[b-1][b]);
   }
   priority_queue<int,vector<int>,greater<int>> available;
   for(int j=0;j<n;j++){
     for(int b=j+1;b<=n;b++)for(unsigned i=0;i<jobs[j][b];i++)available.push(b);
     unsigned quota=(prefix[j+1]-prefix[j])*slots;
     for(unsigned i=0;i<quota&&!available.empty();i++)available.pop();
     ensure(available.empty()||available.top()>j+1,"EDF violated deadline");
   }
   ensure(available.empty(),"remaining jobs");
   ensure(prefix[n]>=ceil(total)&&prefix[n]>=now&&prefix[n]<=e&&e<=upper,"bounds");
   cout<<dim<<","<<q<<","<<ef<<","<<slots<<","<<n<<","<<all<<","<<group<<","<<total<<","<<ceil(total)<<","<<now<<","<<prefix[n]<<","<<e<<","<<upper<<"\n";
 }
};
#ifndef ROW_BARRIER
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
#ifdef FASHION
 PackedDB db(ix,true);
#endif
 Solver model(ix);
 cout<<"dim,query,ef,slots,pops,full,cluster,mandatory,volume,immediate,ideal,eager,fullrounds\n";
 for(int a=5;a<argc;a++){
    int ef=atoi(argv[a]);int n=0;
    for(auto&q:ix.queries){
       auto t=model.exact(q,ef);
       Envelope summary(t.steps.size());
#ifdef FASHION
       auto v=paths(q,db,t,0);
       summary.build(t,[&](const Point&p,int k){return v[p.value.second][k];});
#else
       summary.build(t,[&](const Point&p,int k){return k?p.value.first:p.bound[4];});
       ensure(summary.total==unsigned(suffix(t,4).lazy+suffix(t,4).rows),"suffix");
#endif
       for(int slots:{2,4,8,12,16,24,32,64})summary.solve(slots,n,ef);
       n++;
    }
    cout.flush();
 }
}
#endif
