#define PARTITION_LIBRARY
#include "partition.cc"
#undef PARTITION_LIBRARY
struct Pair {double fit=0,test=0;};
static Pair operator+(Pair a,Pair b){return {a.fit+b.fit,a.test+b.test};}
static Pair operator*(double w,Pair a){return {w*a.fit,w*a.test};}
using Costs=array<array<Pair,N+1>,N>;
void choose(Pair& a,Pair b){if(b.fit<a.fit)a=b;}
Costs add(Costs a,const Costs& b){for(int i=0;i<N;i++)for(int j=i+1;j<=N;j++)a[i][j]=a[i][j]+b[i][j];return a;}
Costs summary(const Matrix& train,const Matrix& test,int lo,int hi){
 Costs x{};
 for(int l=lo;l<hi;l++)for(int i=0;i<N;i++)for(int j=i+1;j<=N;j++)
    x[i][j]=x[i][j]+Pair{train.m[l][i][j],test.m[l][i][j]};
 return x;
}
Pair oracle(const Costs& c,double p){
 Pair v[N+1]{};
 for(int i=N-1;i>=0;i--){
    v[i]=c[i][N];double q=p;
    for(int j=i+1;j<N;j++,q*=p)choose(v[i],c[i][j]+q*v[j]);
 }
 return v[0];
}
struct Result{
 Pair safe,restart,update,reset;
};
Result solve(const Costs& early,const Costs& late,double p,double acc){
 // Confidence is observed only after the boundary. Each signal is a noisy
 // independent indication of the actual underlying hypothetical acceptance.
 double yes=acc*p+(1-acc)*(1-p);
 double posterior[2]={(1-acc)*p/(1-yes),acc*p/yes};
 Costs warm{},reset{},one{},forget{};
 for(int b=0;b<1<<(N-1);b++){
   double w=1;double reach[N][N+1]{};
   for(int i=0;i<N;i++)reach[i][i]=1;
   for(int j=1;j<N;j++){
      int y=b>>(j-1)&1;w*=y?yes:1-yes;
      for(int i=0;i<j;i++)reach[i][j]=reach[i][j-1]*posterior[y];
   }
   if(w==0)continue;
   Costs ready{},restart{};
   for(int i=N-1;i>=0;i--)for(int j=i+1;j<=N;j++){
      ready[i][j]=late[i][j];
      Pair first=late[i][j],discard=late[i][j];
      for(int k=i+1;k<j;k++){
        choose(ready[i][j],late[i][k]+reach[i][k]*ready[k][j]);
        choose(first,late[i][k]+reach[i][k]*late[k][j]);
        choose(discard,late[i][k]+reach[i][k]*(early[k][j]+late[k][j]));
      }
      // A restarted suffix only reexecutes the part of the next segment taken in that restart.
      // For exact multiple segments, later jobs are independent of the earlier lost work.
      one[i][j]=one[i][j]+w*first;
      forget[i][j]=forget[i][j]+w*discard;
   }
   // Recompute restart using a full recompute DP for any segment after the first.
   for(int i=N-1;i>=0;i--)for(int j=i+1;j<=N;j++){
      restart[i][j]=late[i][j]+early[i][j];
      Pair first=late[i][j];
      for(int k=i+1;k<j;k++){
        choose(restart[i][j],late[i][k]+early[i][k]+reach[i][k]*restart[k][j]);
        choose(first,late[i][k]+reach[i][k]*restart[k][j]);
      }
      warm[i][j]=warm[i][j]+w*ready[i][j];
      reset[i][j]=reset[i][j]+w*first;
   }
 }
 return {oracle(add(early,warm),p),oracle(add(early,reset),p),
         oracle(add(early,one),p),oracle(add(early,forget),p)};
}
int main(int argc,char**argv){
 Data d(argv[1]);int L=d.L,E=d.E;int cases=stoi(argv[2]);
 vector<Sample*> fold[2];map<string,int> n;
 for(auto& p:d.cases)if(p.n>=N+16)fold[n[p.task]++&1].push_back(&p);
 mt19937 rng(3887);
 vector<Window> blocks[2];
 for(int j=0;j<2;j++)for(int it=0;it<cases;it++){
    auto& p=*fold[j][rng()%fold[j].size()];
    int start=16+rng()%(p.n-N-15);
    blocks[j].emplace_back(p,start,E,L);
 }
 cout<<"model,service,placement,fold,scope,stage,p,quality,n,fixed,kept,reset,kept1,reset1\n";
 for(auto c:options)for(int i:{0,1,2,3,5}){
    if(c.spec=="attention"||c.spec=="verycheap"||c.spec=="dense")continue;
    Matrix sums[2]={Matrix(L+1),Matrix(L+1)};
    vector<Matrix> costs[2];
    for(int j=0;j<2;j++)for(auto& w:blocks[j]){
       costs[j].push_back(w.cost(i,c));sums[j].add(costs[j].back());
    }
    for(int j=0;j<2;j++){
      auto score=[](const Matrix& m){double t=0;for(auto& r:m.m)t+=r[0][N];return t;};
      stable_sort(costs[j].begin(),costs[j].end(),[&](auto&a,auto&b){return score(a)>score(b);});
      Matrix tail(L+1);
      int ntail=cases/10;
      for(int k=0;k<ntail;k++)tail.add(costs[j][k]);
      for(bool rare:{false,true}){
        auto& train=sums[1-j];auto& test=rare?tail:sums[j];
        int sz=rare?ntail:cases;
        for(int point:{0,L/4,L/2,L*3/4}){
          auto early=summary(train,test,0,point),late=summary(train,test,point,L+1);
          for(double p:{.5,.65,.8,.9})for(double q:{.5,.7,.85,.95,1.}){
            Pair fixed=oracle(add(early,late),p);
            auto a=solve(early,late,p,q);
            if(q==.5)assert(fabs(fixed.fit-a.restart.fit)<1e-5);
            assert(a.safe.fit<=a.restart.fit+1e-5);
            cout<<argv[1]<<','<<c.spec<<','<<labels[i]<<','<<j<<','<<(rare?"tail":"all")<<','<<point<<','<<p<<','<<q<<','<<sz;
            for(auto v:{fixed,a.safe,a.restart,a.update,a.reset})cout<<','<<v.test/sz;
            cout<<'\n';
          }
        }
      }
    }
 }
}
