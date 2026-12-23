// Same local weights, single-thread FP32 equations as frontier/music. Each
// lane has its own prefix boundary. Uncommitted KV rows may contain poison.
#pragma once
#include "../frontier/music/decoder.hh"
#include "../cohort/product.hh"
#include <cassert>
#include <memory>
#include <bit>
#include <cstdint>
#include <iomanip>
using pc::Tokens;
static_assert(pc::B==H&&pc::V==V);
namespace sweep {
constexpr int warm=8,limit=80;
struct CacheLayer : Layer{
    CacheLayer(const Reader&r,int j):Layer(r,j){}
    void reset(int b,int len=limit){k.resize(0);v.resize(0);k.resize(b*D*len,NAN);v.resize(b*D*len,NAN);}
    void update(Vec&x,int steps,const vector<int>&base){
        int batch=base.size(),n=steps*batch;assert(x.size()==size_t(n)*D);
        Vec z=n1(x),q=project(z,wq), ka=project(z,wk),va=project(z,wv),out(x.size());
        vector<int> offsets(n);
        for(int i=0;i<n;i++){
            int slot=i%batch;
            int t=base[slot]+i/batch;
            offsets[i]=t;
            assert(t<limit);
            copy_n(ka.data()+i*D,D,k.data()+(t*batch+slot)*D);
            copy_n(va.data()+i*D,D,v.data()+(t*batch+slot)*D);
        }
        float prob[limit];
        for(int i=0;i<n;i++)for(int h=0;h<D;h+=K){
            const int count=offsets[i]+1;float hi=-INFINITY;
            const auto*u=q.data()+i*D+h;
            for(int t=0;t<count;t++){
                auto f=k.data()+(t*batch+i%batch)*D+h;
                float acc=0;
                for(int a=0;a<K;a++)acc+=u[a]*f[a];
                prob[t]=acc*.125f;hi=max(hi,prob[t]);
            }
            float den=0;
            for(int t=0;t<count;t++)den+=(prob[t]=expf(prob[t]-hi));
            float*dst=out.data()+i*D+h;
            for(int t=0;t<count;t++){
                auto f=v.data()+(t*batch+i%batch)*D+h;float frac=prob[t]/den;
                for(int a=0;a<K;a++)dst[a]+=frac*f[a];
            }
        }
        z=project(out,wo);
        for(size_t j=0;j<x.size();j++)x[j]+=z[j];
        z=project(n2(x),w1);
        for(float&v0:z)v0*=.5f*(1+erff(v0*0.70710678118655f));
        z=project(z,w2,F);
        for(size_t j=0;j<x.size();j++)x[j]+=z[j];
    }
};
inline uint64_t digest(const float*x){
    uint64_t a=1013;
    for(int i=0;i<H*V;i++){assert(isfinite(x[i]));a=(a^bit_cast<uint32_t>(x[i]))*1099511628211ULL;}
    return a;
}
struct Model{
    Reader reader;
    Ends ends;
    vector<CacheLayer> layers;
    Model():reader(),ends(reader){
        layers.reserve(L);for(int i=0;i<L;i++)layers.emplace_back(reader,i);
    }
    void reset(int b){for(auto &v:layers)v.reset(b);}
    Vec execute(const vector<Tokens>&prev,int steps,const vector<int>&base){
        int b=base.size();assert(prev.size()==size_t(steps*b));
        Vec x(prev.size()*D);
        for(int i=0;i<int(prev.size());i++){
            int pos=base[i%b]+i/b;
            auto dst=x.data()+i*D;
            for(int h=0;h<H;h++){
                auto a=prev[i][h];assert(a>=0&&a<=V);
                for(int j=0;j<D;j++)dst[j]+=ends.emb[h][a*D+j];
            }
            for(int j=0;j<D;j++)dst[j]+=ends.pos[pos*D+j];
        }
        for(auto&l:layers)l.update(x,steps,base);
        return ends.scores(x);
    }
};
struct Prefix{
    array<Tokens,warm> sample;
    array<uint64_t,warm> hash;
};
inline vector<Prefix> read(int n,string key="run"){
    assert(1<=n&&n<=32);vector<Prefix> all(32);
    ifstream inp("work/"+key+".ids",ios::binary),target("work/"+key+".p.logits",ios::binary);
    assert(inp&&target);inp.seekg(20);target.seekg(20);
    Vec x(H*V);
    for(int j=0;j<warm;j++)for(int b=0;b<32;b++){
        auto &s=all[b];
        assert(inp.read((char*)s.sample[j].data(),4*H));
        assert(target.read((char*)x.data(),4*H*V));
        s.hash[j]=digest(x.data());
    }
    all.resize(n);return all;
}
} // namespace sweep
