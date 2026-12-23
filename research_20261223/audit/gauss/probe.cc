#include "net.hh"
using namespace push;
int main(){
 Net m;mt19937_64 gen(52361);normal_distribution<double> normal;
 State states[MaxBatch];int times[MaxBatch];
 ofstream f("probe.csv");f<<setprecision(17);
 for(int id:{0,3,17}){
  m.prepare(id);
  for(int j=0;j<MaxBatch;j++){
   times[j]=(99-7*j+100)%100;
   for(auto&v:states[j])v=normal(gen);
  }
  Eps ref[MaxBatch];
  for(int j=0;j<MaxBatch;j++){
   m.forward(states+j,times+j,1,ref+j);
   if(j==0||j==7||j==14){
    f<<id<<","<<times[j];for(auto v:states[j])f<<","<<v;for(auto v:ref[j])f<<","<<v;f<<"\n";
   }
  }
  for(int b=1;b<=MaxBatch;b++){
   Eps y[MaxBatch];int changes=0;double err=0;
   auto s=chrono::steady_clock::now();m.forward(states,times,b,y);auto us=chrono::duration_cast<chrono::microseconds>(chrono::steady_clock::now()-s).count();
   for(int j=0;j<b;j++)for(int k=0;k<M;k++){
    assert(isfinite(y[j][k]));changes+=y[j][k]!=ref[j][k];err=max(err,abs(double(y[j][k])-ref[j][k]));
   }
   printf("%d,%d,%lld,%d,%.8g\n",id,b,us,changes,err);
  }
 }
}
