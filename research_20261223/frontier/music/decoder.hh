#pragma once
#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
constexpr int D=1024, H=8, V=2048, L=24, F=4096, A=16, K=D/A;
using Vec=vector<float>;
struct Reader {
    struct Row {string source; long pos,n;};
    map<string,Row> data;
    Reader() {ifstream f("work/weights.tsv"); Row e; string key; while(f>>key>>e.source>>e.pos>>e.n)data[key]=e;}
    Vec operator()(string key,int n,int bits=0) const {
        auto &r=data.at(key);assert(r.n==n);
        ifstream f(r.source,ios::binary);f.seekg(r.pos);vector<__fp16> w(n);f.read((char*)w.data(),2*n);assert(f);
        Vec x(w.begin(),w.end());
        if(bits){
            int q=(1<<(bits-1))-1;
            for(int i=0;i<n;i+=64){
                float m=0;
                for(int j=i;j<i+64;j++)m=max(m,abs(x[j]));
                if(m>0){float s=m/q;for(int j=i;j<i+64;j++)x[j]=roundf(x[j]/s)*s;}
            }
        }
        return x;
    }
};
static const string stem="decoder.model.decoder.";
struct Norm {
    Vec w,b;
    Norm(const Reader&r,string name):w(r(name+".weight",D)),b(r(name+".bias",D)){}
    Vec operator()(const Vec& x)const {
        Vec y(x.size());
        for(int i=0;i<x.size();i+=D){
            double m=0,v=0;
            for(int j=0;j<D;j++)m+=x[i+j];
            m/=D;
            for(int j=0;j<D;j++){double a=x[i+j]-m;v+=a*a;}
            double s=1/sqrt(v/D+1e-5);
            for(int j=0;j<D;j++)y[i+j]=(x[i+j]-m)*s*w[j]+b[j];
        }
        return y;
    }
};
static Vec project(const Vec&x,const Vec&w,int width=D) {
    int n=x.size()/width,d=w.size()/width;
    Vec y(n*d);
    cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,n,d,width,1,x.data(),width,w.data(),width,0,y.data(),d);
    return y;
}
struct Layer {
    string name;
    Norm n1,n2;
    Vec wq,wk,wv,wo,w1,w2,k,v;
    Layer(const Reader&r,int id,int bits=0): name(stem+"layers."+to_string(id)+"."),
        n1(r,name+"self_attn_layer_norm"), n2(r,name+"final_layer_norm"),
        wq(r(name+"self_attn.q_proj.weight",D*D,bits)), wk(r(name+"self_attn.k_proj.weight",D*D,bits)),
        wv(r(name+"self_attn.v_proj.weight",D*D,bits)), wo(r(name+"self_attn.out_proj.weight",D*D,bits)),
        w1(r(name+"fc1.weight",D*F,bits)), w2(r(name+"fc2.weight",D*F,bits)) {}
    void run(Vec&x,int B) {
        const int n=x.size()/D, offset=k.size()/D;
        assert(n%B==0&&offset%B==0);
        Vec z=n1(x),q=project(z,wq), ka=project(z,wk),va=project(z,wv),out(x.size());
        k.insert(k.end(),ka.begin(),ka.end());v.insert(v.end(),va.begin(),va.end());
        Vec p((n+offset)/B);
        for(int i=0;i<n;i++)for(int a=0;a<D;a+=K){
            const float *u=q.data()+i*D+a;
            float *w=out.data()+i*D+a;
            const int len=(offset+i)/B+1;
            float m=-INFINITY;
            for(int j=0;j<len;j++){
                auto b=k.data()+(j*B+i%B)*D+a;
                float s=0;for(int d=0;d<K;d++)s+=u[d]*b[d];
                p[j]=s*0.125f;m=max(m,p[j]);
            }
            float den=0;
            for(int j=0;j<len;j++)den+=(p[j]=expf(p[j]-m));
            for(int j=0;j<len;j++){
                auto b=v.data()+(j*B+i%B)*D+a;
                float s=p[j]/den;
                for(int d=0;d<K;d++)w[d]+=s*b[d];
            }
        }
        z=project(out,wo);
        for(int i=0;i<x.size();i++)x[i]+=z[i];
        z=project(n2(x),w1);
        for(auto&u:z)u*=.5f*(1+erff(u*0.70710678118655f));
        z=project(z,w2,F);
        for(int i=0;i<x.size();i++)x[i]+=z[i];
    }
};
struct Ends {
    Norm norm;
    Vec heads,pos;
    array<Vec,H> emb;
    Ends(const Reader&r): norm(r,stem+"layer_norm"),pos(r(stem+"embed_positions.weights",2048*D)){
        for(int t=0;t<80;t++)for(int j=0;j<D;j++){
            double th=t*pow(10000.,-(j%(D/2))/511.);
            assert(abs(pos[t*D+j]-(j<D/2?cos(th):sin(th)))<.0004);
        }
        for(int h=0;h<H;h++){
            auto w=r("decoder.lm_heads."+to_string(h)+".weight",V*D);
            heads.insert(heads.end(),w.begin(),w.end());
            emb[h]=r(stem+"embed_tokens."+to_string(h)+".weight",(V+1)*D);
        }
    }
    Vec input(const vector<int>&prev,int t)const {
        int B=prev.size()/H;
        Vec x(B*D);
        for(int i=0;i<B;i++){
            for(int h=0;h<H;h++){
                int y=prev[i*H+h];assert(0<=y&&y<=V);
                for(int d=0;d<D;d++)x[i*D+d]+=emb[h][y*D+d];
            }
            for(int d=0;d<D;d++)x[i*D+d]+=pos[t*D+d];
        }
        return x;
    }
    Vec scores(const Vec&x)const{return project(norm(x),heads);}
};
