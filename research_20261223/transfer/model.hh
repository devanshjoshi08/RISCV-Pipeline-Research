#pragma once
#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>
#include <fstream>
#include <iostream>
#include <map>
#include <bit>
#include <string>
#include <memory>
#define PC_HEADS 9
#define PC_VOCAB 1024
#define SWEEP_CUSTOM_MODEL
#include "../cohort/product.hh"
using namespace std;
using pc::Tokens;
using Vec=vector<float>;
constexpr int D=1024,H=pc::B,V=pc::V,L=14,K=64,BOS=1025;
namespace sweep {
constexpr int room=32, limit=192;
inline int warm=16;
struct Prefix{vector<Tokens>sample;vector<uint64_t>hash;};
inline uint64_t digest(const float*x){
    uint64_t a=1013;
    for(int i=0;i<H*V;i++){assert(isfinite(x[i]));a=(a^bit_cast<uint32_t>(x[i]))*1099511628211ULL;}
    return a;
}
struct Read{
    map<string,pair<int,int>> ix;
    ifstream f;
    Read():f("model.safetensors",ios::binary){
        ifstream meta("weights.tsv");string name;int a,n;
        while(meta>>name>>a>>n)ix[name]={a,n};
        assert(f&&ix.size()>100);
    }
    Vec operator()(string name,int n,bool clip=false){
        auto [pos,len]=ix.at(name);assert(clip?n<=len:n==len);
        Vec w(n);f.seekg(pos);assert(f.read((char*)w.data(),n*4));return w;
    }
};
struct Condition{
    int prompt,voice;
    Vec a,b;
    void get(ifstream&f){
        assert(f.read((char*)&prompt,4)&&f.read((char*)&voice,4));
        assert(prompt>0&&prompt<=room&&voice>0&&voice<=room);
        a.resize(prompt*D);b.resize(voice*D);
        assert(f.read((char*)a.data(),4*a.size())&&f.read((char*)b.data(),4*b.size()));
    }
};
inline Vec project(const Vec&x,const Vec&w){
    assert(x.size()%D==0&&w.size()%D==0);
    int m=x.size()/D,n=w.size()/D;
    assert(m>=2);
    Vec y(m*n);
    cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,m,n,D,1,x.data(),D,w.data(),D,0,y.data(),n);
    return y;
}
struct Norm{
    Vec w,b;
    Norm(Read&r,string k):w(r(k+".weight",D)),b(r(k+".bias",D)){}
    Vec operator()(const Vec&x)const{
        Vec y(x.size());
        for(int i=0;i<(int)x.size();i+=D){
            double m=0,v=0;
            for(int j=0;j<D;j++)m+=x[i+j];
            m/=D;
            for(int j=0;j<D;j++){double d=x[i+j]-m;v+=d*d;}
            double a=1/sqrt(v/D+1e-5);
            for(int j=0;j<D;j++)y[i+j]=(x[i+j]-m)*a*w[j]+b[j];
        }
        return y;
    }
};
static const string stem="decoder.model.decoder.";
struct Attn{
    Norm norm;
    Vec q,k,v,o,keys,values;
    Attn(Read&r,string path):norm(r,path+"_layer_norm"),
        q(r(path+".q_proj.weight",D*D)),k(r(path+".k_proj.weight",D*D)),
        v(r(path+".v_proj.weight",D*D)),o(r(path+".out_proj.weight",D*D)){}
    void reset(int batch){keys.assign(batch*limit*D,NAN);values.assign(batch*limit*D,NAN);}
    void project_memory(const Vec&z){keys=project(z,k);values=project(z,v);}
    void run(Vec&x,const vector<int>&t,const vector<int>&who,const vector<Condition>&conds,bool cross){
        auto z=norm(x),query=project(z,q);
        const int n=t.size(),b=who.size();
        if(!cross){
            auto a=project(z,k),d=project(z,v);
            for(int i=0;i<n;i++){
                auto dest=(size_t(t[i])*b+i%b)*D;
                assert(dest+D<=keys.size());
                copy_n(a.data()+i*D,D,keys.data()+dest);
                copy_n(d.data()+i*D,D,values.data()+dest);
            }
        }
        Vec out(x.size());
        float temp[limit];
        for(int i=0;i<n;i++){
            int j=i%b,id=who[j];
            auto &c=conds[id];
            int lo=cross?0:room-c.prompt,hi=cross?c.voice:t[i]+1;
            if(lo>=hi)continue; // masked prefix padding
            int stride=cross?D:b*D;
            size_t start=cross?id*room*D:j*D;
            for(int a=0;a<D;a+=K){
                auto y=query.data()+i*D+a;
                float high=-INFINITY;
                for(int u=lo;u<hi;u++){
                    auto p=keys.data()+start+u*stride+a;
                    float m=0;
                    for(int h=0;h<K;h++)m+=y[h]*p[h];
                    high=max(high,temp[u]=m*.125f);
                }
                float den=0;
                for(int u=lo;u<hi;u++)den+=(temp[u]=expf(temp[u]-high));
                auto dst=out.data()+i*D+a;
                for(int u=lo;u<hi;u++){
                    auto p=values.data()+start+u*stride+a;
                    float prob=temp[u]/den;
                    for(int h=0;h<K;h++)dst[h]+=prob*p[h];
                }
            }
        }
        auto m=project(out,o);
        for(size_t i=0;i<x.size();i++)x[i]+=m[i];
    }
};
struct Layer{
    string name;Attn self,cond;Norm norm;Vec fc1,fc2;
    Layer(Read&r,int i):name(stem+"layers."+to_string(i)+"."),
        self(r,name+"self_attn"),cond(r,name+"encoder_attn"),norm(r,name+"final_layer_norm"),
        fc1(r(name+"fc1.weight",D*D)),fc2(r(name+"fc2.weight",D*D)){}
    void run(Vec&x,const vector<int>&t,const vector<int>&who,const vector<Condition>&conds){
        self.run(x,t,who,conds,false);
        cond.run(x,t,who,conds,true);
        auto y=project(norm(x),fc1);
        for(float&u:y)u*=.5f*(1+erff(u*0.70710678118655f));
        auto z=project(y,fc2);
        for(size_t i=0;i<x.size();i++)x[i]+=z[i];
    }
};
struct Model{
    Read r;Norm norm;
    vector<Layer> layers;
    vector<Condition> conds;
    vector<int> who;
    Vec pos,head;array<Vec,H> emb;
    Model():norm(r,stem+"layer_norm"),pos(r(stem+"embed_positions.weights",limit*D,true)){
        ifstream f("cond.bin",ios::binary);int n;assert(f.read((char*)&n,4)&&n==24);
        conds.resize(n);Vec all(n*room*D);
        for(int j=0;j<n;j++){
            auto& c=conds[j];c.get(f);
            copy(c.b.begin(),c.b.end(),all.begin()+j*room*D);
        }
        for(int h=0;h<H;h++){
            auto w=r("decoder.lm_heads."+to_string(h)+".weight",V*D,true);
            head.insert(head.end(),w.begin(),w.end());
            emb[h]=r(stem+"embed_tokens."+to_string(h)+".weight",(BOS+1)*D,true);
        }
        layers.reserve(L);
        for(int i=0;i<L;i++){
            layers.emplace_back(r,i);
            layers.back().cond.project_memory(all);
        }
    }
    void reset(const vector<int>&ids){
        who=ids;int b=who.size();assert(b>=2);
        for(auto&l:layers)l.self.reset(b);
        vector<int>t(b*room);Vec x(t.size()*D);
        for(int i=0;i<int(t.size());i++){
            auto&c=conds[who[i%b]];
            int p=(t[i]=i/b)+c.prompt-room;
            if(p>=0)for(int j=0;j<D;j++)x[i*D+j]=c.a[p*D+j]+pos[p*D+j];
        }
        for(auto&l:layers)l.run(x,t,who,conds);
    }
    Vec execute(const vector<Tokens>&prev,int steps,const vector<int>&base){
        int b=who.size();assert(prev.size()==size_t(steps*b)&&base.size()==who.size());
        vector<int>t(prev.size());Vec x(t.size()*D);
        for(int i=0;i<int(t.size());i++){
            int p=base[i%b]+i/b;
            t[i]=room+p;assert(p>=0&&t[i]<limit);
            auto y=x.data()+i*D;
            for(int h=0;h<H;h++){
                int a=prev[i][h];assert((0<=a&&a<V)||a==BOS);
                for(int j=0;j<D;j++)y[j]+=emb[h][a*D+j];
            }
            int a=(conds[who[i%b]].prompt+p)*D;
            for(int j=0;j<D;j++)y[j]+=pos[a+j];
        }
        for(auto&l:layers)l.run(x,t,who,conds);
        return project(norm(x),head);
    }
};
}
