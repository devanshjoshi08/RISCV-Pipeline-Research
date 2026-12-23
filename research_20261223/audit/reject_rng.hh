#pragma once
#include <algorithm>
#include <cassert>
#include <bit>
#include <cmath>
#include <cstdint>
#include <vector>
namespace rejection {
using U=uint64_t;
inline U mix(U x){
    x+=0x9e3779b97f4a7c15ULL;
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
inline double uniform(int purpose,int tree,int parent,int k,int draw){
    U key=U(purpose)<<56|U(tree)<<48|U(parent)<<32|U(k)<<24|U(draw);
    return (double(mix(key)>>12)+0.5)*0x1p-52;
}
inline U digest(const float* z,int n){
    U v=14695981039346656037ULL;
    for(int j=0;j<n;j++)v=(v^std::bit_cast<uint32_t>(z[j]))*1099511628211ULL;
    return v;
}
inline double sum(const std::vector<double>& v){
    double z=0,e=0;for(double a:v){
        double y=a-e,t=z+y;e=(t-z)-y;z=t;
    }
    return z;
}
inline std::vector<double> weights(const float* logits,int n){
    double mx=*std::max_element(logits,logits+n);std::vector<double> q(n);
    for(int j=0;j<n;j++){q[j]=std::exp(double(logits[j])-mx);assert(q[j]>0&&q[j]<=1);}
    return q;
}
inline int choose(const std::vector<double>& q,double u){
    double total=sum(q);assert(total>0&&u>0&&u<1);
    double cut=u*total,run=0,err=0;int last=-1;
    for(int j=0;j<q.size();j++)if(q[j]){
        last=j;double y=q[j]-err,t=run+y;err=(t-run)-y;run=t;
        if(cut<run)return j;
    }
    assert(last>=0);return last;
}
inline std::vector<int> sample(const float* logits,int n,int tree,int parent,int width){
    auto q=weights(logits,n);std::vector<int> ids;
    for(int k=0;k<width;k++){
        int id=choose(q,uniform(1,tree,parent,k,0));
        ids.push_back(id);q[id]=0;
    }
    return ids;
}
}
