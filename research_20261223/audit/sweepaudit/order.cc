#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>
#include <vector>
#include <algorithm>
#include <random>
#include <cstdio>
#include <cmath>
using namespace std;
int main(){
 mt19937 gen(593);
 normal_distribution<float> norm;
 puts("in,out,method,changed,maxabs");
 for(auto [k,d]:vector<pair<int,int>>{{1024,1024},{4096,1024},{1024,4096},{1024,16384}}){
  vector<float>x(2*k),w(d*k),wt(k*d),out(2*d),ref(2*d);
  for(auto &v:x)v=norm(gen);
  for(int i=0;i<d;i++)for(int j=0;j<k;j++)w[i*k+j]=wt[j*d+i]=float(__fp16(norm(gen)));
  cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,2,d,k,1,x.data(),k,w.data(),k,0,ref.data(),d);
  auto check=[&](const char* name){
   int neq=0;float hi=0;for(int i=0;i<d;i++){neq+=ref[i]!=out[i];hi=max(hi,abs(ref[i]-out[i]));}
   printf("%d,%d,%s,%d,%g\n",k,d,name,neq,hi);
  };
  cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,1,d,k,1,x.data(),k,w.data(),k,0,out.data(),d);check("gemm");
  cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasNoTrans,1,d,k,1,x.data(),k,wt.data(),d,0,out.data(),d);check("gemmT");
  cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasNoTrans,2,d,k,1,x.data(),k,wt.data(),d,0,out.data(),d);check("gemmT2");
  cblas_sgemv(CblasRowMajor,CblasTrans,k,d,1,wt.data(),d,x.data(),1,0,out.data(),1);check("gemvT");
  fill(out.begin(),out.end(),0);
  for(int i=0;i<k;i++)for(int j=0;j<d;j++)out[j]=fmaf(wt[i*d+j],x[i],out[j]);
  check("fma");
  fill(out.begin(),out.end(),0);
  for(int i=0;i<k;i++)for(int j=0;j<d;j++)out[j]+=wt[i*d+j]*x[i];
  check("ordered");
 }
}
