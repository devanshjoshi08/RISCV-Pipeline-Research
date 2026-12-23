#define PARTITION_LIBRARY
#include "partition.cc"
#undef PARTITION_LIBRARY
int main(){
  mt19937 rng(1539);
  int pass=0;
  constexpr int levels=3;
  for(int rep=0;rep<100;rep++){
     Matrix m(levels);
     for(auto& f:m.m)for(int i=0;i<N;i++)for(int j=i+1;j<=N;j++)f[i][j]=1+rng()%100;
     double prob=(rng()%99+1)*.01;
     Solve s(m,prob);
     double any=1e90,steady=any;
     for(int mask=0;mask<(1<<(2*(N-1)));mask++){
        int ends[levels+1]={};
        bool fixed=true;
        double cost=0;
        for(int j=1;j<=N;j++){
           int split=j==N?0:(mask>>(2*(j-1)))&3;
           if(split&&split!=3)fixed=false;
           for(int k=split;k<levels;k++){
              int left=ends[k];cost+=pow(prob,left)*m.m[k][left][j];ends[k]=j;
           }
        }
        any=min(any,cost);if(fixed)steady=min(steady,cost);
     }
     assert(abs(any-s.dynamic)<1e-8&&abs(steady-s.fixed)<1e-8);
     assert(abs(any-s.eval(m,true))<1e-8&&abs(steady-s.eval(m,false))<1e-8);
     pass++;
  }
  cout<<pass<<" random two-way and nested partition equalities verified\n";
}
