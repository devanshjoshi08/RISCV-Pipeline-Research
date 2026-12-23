#include "trace.hh"
#include <tuple>
#include <bitset>
constexpr int N=8;
using Rect=array<array<double,N+1>,N>;
struct Matrix {
 vector<Rect> m;
 Matrix(int L):m(L){}
 void add(const Matrix& b){
   for(int l=0;l<m.size();l++)for(int i=0;i<N;i++)for(int j=i+1;j<=N;j++)m[l][i][j]+=b.m[l][i][j];
 }
};
struct Solve {
 const Matrix& C;
 double w[N+1];int L;
 vector<array<array<int,N+1>,N>> cut;
 array<array<int,N+1>,N> split;
 Rect stat{};
 double fixed=0,dynamic=0;
 Solve(const Matrix& c,double prob):C(c),L(c.m.size()),cut(L){
    w[0]=1;for(int i=1;i<=N;i++)w[i]=w[i-1]*prob;
    Rect u{};
    for(int l=L-1;l>=0;l--){
       for(int i=N-1;i>=0;i--)for(int j=i+1;j<=N;j++){
          stat[i][j]+=w[i]*c.m[l][i][j];u[i][j]+=w[i]*c.m[l][i][j];
          int k=0;
          for(int z=i+1;z<j;z++)if(u[i][z]+u[z][j]<u[i][j]){
             u[i][j]=u[i][z]+u[z][j];k=z;
          }
          cut[l][i][j]=k;
       }
    }
    dynamic=u[0][N];
    for(int i=N-1;i>=0;i--)for(int j=i+1;j<=N;j++){
       int k=0;
       for(int z=i+1;z<j;z++)if(stat[i][z]+stat[z][j]<stat[i][j]){
          stat[i][j]=stat[i][z]+stat[z][j];k=z;
       }
       split[i][j]=k;
    }
    fixed=stat[0][N];assert(dynamic<=fixed+1e-7*(1+fixed));
 }
 double eval(const Matrix& m,bool dynamic,int l=0,int i=0,int j=N)const{
   if(l==L)return 0;
   int k=dynamic?cut[l][i][j]:split[i][j];
   if(k)return eval(m,dynamic,l,i,k)+eval(m,dynamic,l,k,j);
   return w[i]*m.m[l][i][j]+eval(m,dynamic,l+1,i,j);
 }
};
struct Config{string spec;double base,gpu,setup;bool overlap;};
vector<Config> options={
 {"cpu",5,.1,2,true},{"fused",5,.1,0,true},{"dma",1.25,.03,0,false},{"dense",8,.1,0,false},
 {"verycheap",.25,.015,0,false},{"attention",1,.1,0,true}
};
constexpr int NP=7;
string labels[]={"cpu","qtr","half","full","qtrhead","head","tail"};
struct Window{
 int E,L;
 vector<array<bitset<256>,N>> work;
 vector<bitset<256>> qtr,half;
 Window(const Sample& p,int t,int E,int L):E(E),L(L),work(L),qtr(L),half(L){
   for(int l=0;l<L;l++){
      double f[256]={};int order[256];
      for(int i=0;i<t;i++)for(int e:p.rows[i*L+l])f[e]+=exp2((i-t)/8.);
      iota(order,order+E,0);
      sort(order,order+E,[&](int a,int b){return f[a]>f[b]||(f[a]==f[b]&&a<b);});
      for(int k=0;k<E/2;k++){
          if(k<E/4)qtr[l].set(order[k]);
          half[l].set(order[k]);
      }
      for(int j=0;j<N;j++)for(int e:p.rows[(t+j)*L+l])work[l][j].set(e);
   }
 }
 Matrix cost(int placement,Config& c)const{
   Matrix m(L+1);
   for(int l=0;l<=L;l++){
     bitset<256> resident;
     if(l<L){
       if(placement==1)resident=qtr[l];
       if(placement==2)resident=half[l];
       if(placement==3||(placement==4&&l<L/4)||(placement==5&&l<L/2)||(placement==6&&l>=L/2))resident.set();
     }
     for(int i=0;i<N;i++){
       bitset<256> active;
       for(int j=i+1;j<=N;j++){
         if(l==L){m.m[l][i][j]=c.base*5+.125*c.base*(j-i);continue;}
         active|=work[l][j-1];
         double h=(active&resident).count(),a=active.count(),r=a-h;
         double local=c.gpu*h,remote=r+(r?c.setup:0);
         double core=c.overlap?max(local,remote):local+remote;
         m.m[l][i][j]=c.base*(1+.025*(j-i))+core;
       }
     }
   }
   return m;
 }
};
#ifndef PARTITION_LIBRARY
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
 cout<<"model,service,placement,p,n,fused,single,static_train,dynamic_train,static_oracle,dynamic_oracle\n";
 for(auto c:options)for(int i=0;i<NP;i++){
    Matrix sums[2]={Matrix(L+1),Matrix(L+1)};
    vector<Matrix> costs[2];
    for(int j=0;j<2;j++)for(auto& w:blocks[j]){
       costs[j].push_back(w.cost(i,c));sums[j].add(costs[j].back());
    }
    for(double p:{.5,.65,.8,.9,.95}){
       double fit[2]={},opt[2]={},all=0,one=0;
       for(int j=0;j<2;j++){
          Solve s(sums[1-j],p);
          fit[0]+=s.eval(sums[j],false);fit[1]+=s.eval(sums[j],true);
          for(auto& c:costs[j]){
             Solve a(c,p);opt[0]+=a.fixed;opt[1]+=a.dynamic;
             for(auto& b:c.m){
                all+=b[0][N];
                for(int k=0;k<N;k++)one+=a.w[k]*b[k][k+1];
             }
          }
       }
       double factor=.5/cases;
       cout<<argv[1]<<','<<c.spec<<','<<labels[i]<<','<<p<<','<<2*cases;
       for(auto v:{all,one,fit[0],fit[1],opt[0],opt[1]})cout<<','<<v*factor;
       cout<<'\n';
    }
 }
}
#endif
