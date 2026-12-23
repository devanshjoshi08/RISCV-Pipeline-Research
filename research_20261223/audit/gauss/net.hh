#pragma once
#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <random>
#include <string>
#include <vector>
namespace push {
using namespace std;
constexpr int D=256,L=8,H=4,K=64,T=10,S=100,F=1024,M=20,Obs=20;
constexpr int MaxBatch=16;
using State=array<double,M>;
using Eps=array<float,M>;
static vector<float> load(const char* path){
 ifstream f(path,ios::binary|ios::ate);assert(f);
 size_t bytes=f.tellg();assert(bytes%4==0);
 vector<float> data(bytes/4);f.seekg(0);f.read((char*)data.data(),bytes);assert(f);return data;
}
struct Net{
 vector<float> params=load("cache/ema.f32"),obs=load("cache/obs.f32");
 map<string,pair<int,int>> table;
 struct Lin{
  const float*w=nullptr,*b=nullptr;int in=0,out=0;
  void run(const float*x,int n,float*y)const{
   cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,n,out,in,1,x,in,w,in,0,y,out);
   for(int j=0;j<n;j++)for(int k=0;k<out;k++)y[j*out+k]+=b[k];
  }
 };
 struct Norm{
  const float*s=nullptr,*o=nullptr;
  void run(const float*x,int n,float*y)const{
   for(int row=0;row<n;row++,x+=D,y+=D){
    double sum=0,sq=0;
    for(int k=0;k<D;k++){sum+=x[k];sq+=double(x[k])*x[k];}
    double mean=sum/D,scale=1./sqrt(max(0.,sq/D-mean*mean)+1.e-5);
    for(int k=0;k<D;k++)y[k]=float((x[k]-mean)*scale)*s[k]+o[k];
   }
  }
 };
 struct Block{Lin qkv,self,q,kv,cross,fc1,fc2;Norm n1,n2,n3;};
 Block blocks[L];Lin cond,enc1,enc2,first,head;Norm last;
 const float *pos=nullptr,*cpos=nullptr,*scale=nullptr,*off=nullptr;
 vector<float> mem=vector<float>(L*(S+2)*2*D);
 vector<float> h=vector<float>(MaxBatch*T*D),tmp=h,norm=h,att=h,workspace=vector<float>(MaxBatch*T*F);
 const float* at(const string& name,int n){
  auto it=table.find(name);assert(it!=table.end()&&it->second.second==n);return params.data()+it->second.first;
 }
 Lin linear(string key,int in,int out){
  return {at(key+".weight",in*out),at(key+".bias",out),in,out};
 }
 Norm normalization(string key){
  return {at(key+".weight",D),at(key+".bias",D)};
 }
 Lin proj(string key,int start,int count){
  return {at(key+".in_proj_weight",3*D*D)+start*D*D,at(key+".in_proj_bias",3*D)+start*D,D,count*D};
 }
 Net(){
  ifstream t("tensors.tsv");string name,dims,digest;int start,num,slot;
  while(t>>name>>start>>num>>slot>>dims>>digest){assert(start+num<=int(params.size()));table[name]={start,num};}
  assert(table.size()==170&&obs.size()==32*2*Obs);
  cond=linear("model.cond_obs_emb",Obs,D);
  enc1=linear("model.encoder.0",D,F);enc2=linear("model.encoder.2",F,D);
  first=linear("model.input_emb",2,D);last=normalization("model.ln_f");head=linear("model.head",D,2);
  pos=at("model.pos_emb",T*D);cpos=at("model.cond_pos_emb",3*D);
  scale=at("normalizer.params_dict.obs.scale",Obs);off=at("normalizer.params_dict.obs.offset",Obs);
  for(int i=0;i<L;i++){
   string p="model.decoder.layers."+to_string(i)+".";
   auto&b=blocks[i];
   b.qkv=proj(p+"self_attn",0,3);b.self=linear(p+"self_attn.out_proj",D,D);
   b.q=proj(p+"multihead_attn",0,1);b.kv=proj(p+"multihead_attn",1,2);b.cross=linear(p+"multihead_attn.out_proj",D,D);
   b.fc1=linear(p+"linear1",D,F);b.fc2=linear(p+"linear2",F,D);
   b.n1=normalization(p+"norm1");b.n2=normalization(p+"norm2");b.n3=normalization(p+"norm3");
  }
 }
 void prepare(int id){
  assert(id>=0&&id<32);
  float input[2*Obs];
  for(int k=0;k<2*Obs;k++)input[k]=obs[id*2*Obs+k]*scale[k%Obs]+off[k%Obs];
  constexpr int R=S+2;
  float*x=h.data();
  cond.run(input,2,x+S*D);
  for(int obs=0;obs<2;obs++)for(int k=0;k<D;k++)x[(S+obs)*D+k]+=cpos[(obs+1)*D+k];
  for(int time=0;time<S;time++)for(int k=0;k<D/2;k++){
   double angle=time*exp(-log(10000.)*k/(D/2-1));
   x[time*D+k]=float(sin(angle))+cpos[k];x[time*D+D/2+k]=float(cos(angle))+cpos[D/2+k];
  }
  enc1.run(x,R,workspace.data());
  for(int k=0;k<R*F;k++){
   float v=workspace[k];workspace[k]=v*tanhf(log1pf(expf(v)));
  }
  enc2.run(workspace.data(),R,x);
  for(int i=0;i<L;i++)blocks[i].kv.run(x,R,mem.data()+i*R*2*D);
 }
 static float dot(const float*x,const float*y){
  float a=0,b=0,c=0,d=0;
  for(int k=0;k<K;k+=4){a+=x[k]*y[k];b+=x[k+1]*y[k+1];c+=x[k+2]*y[k+2];d+=x[k+3]*y[k+3];}
  return (a+b+c+d)*.125f;
 }
 static void attention(const float*q,const float*memory,int t,float*dest){
  for(int i=0;i<T;i++)for(int g=0;g<H;g++){
   int start=g*K,count=memory?(i==0?2:3):i+1;
   const float*query=q+i*(memory?D:3*D)+start;
   const float*values[T];float weights[T];float high=-INFINITY;
   for(int k=0;k<count;k++){
    const float*key=memory?memory+(k==0?t:S+k-1)*2*D+start:q+k*3*D+D+start;
    values[k]=key+D;weights[k]=dot(query,key);high=max(high,weights[k]);
   }
   float sum=0;
   for(int k=0;k<count;k++){weights[k]=expf(weights[k]-high);sum+=weights[k];}
   float*o=dest+i*D+start;fill_n(o,K,0.0f);
   for(int k=0;k<count;k++){
    float f=weights[k]/sum;
    for(int j=0;j<K;j++)o[j]+=f*values[k][j];
   }
  }
 }
 void forward(const State*states,const int*times,int batch,Eps*out){
  assert(batch>=1&&batch<=MaxBatch);int n=batch*T;
  for(int b=0;b<batch;b++)for(int i=0;i<T;i++){
   float u=float(states[b][i*2]),v=float(states[b][i*2+1]);
   for(int k=0;k<D;k++)h[(b*T+i)*D+k]=(u*first.w[2*k]+v*first.w[2*k+1]+first.b[k])+pos[i*D+k];
  }
  for(int layer=0;layer<L;layer++){
   auto&z=blocks[layer];
   auto post=[&](){for(int j=0;j<n*D;j++)h[j]+=tmp[j];};
   z.n1.run(h.data(),n,norm.data());z.qkv.run(norm.data(),n,workspace.data());
   for(int b=0;b<batch;b++)attention(workspace.data()+b*T*3*D,nullptr,0,att.data()+b*T*D);
   z.self.run(att.data(),n,tmp.data());post();
   z.n2.run(h.data(),n,norm.data());z.q.run(norm.data(),n,workspace.data());
   for(int b=0;b<batch;b++)attention(workspace.data()+b*T*D,mem.data()+layer*(S+2)*2*D,times[b],att.data()+b*T*D);
   z.cross.run(att.data(),n,tmp.data());post();
   z.n3.run(h.data(),n,norm.data());z.fc1.run(norm.data(),n,workspace.data());
   for(int j=0;j<n*F;j++){float v=workspace[j];workspace[j]=v*(.5f*(1+erff(v*.7071067811865475f)));}
   z.fc2.run(workspace.data(),n,tmp.data());post();
  }
  last.run(h.data(),n,norm.data());
  for(int b=0;b<batch;b++)for(int i=0;i<T;i++)for(int j=0;j<2;j++){
   double v=head.b[j];for(int k=0;k<D;k++)v+=double(norm[(b*T+i)*D+k])*head.w[j*D+k];
   out[b][i*2+j]=float(v);
  }
 }
};
}
