// Optional geometry-sensitive leaf correction. Cost is relative to a
// fixed source/target context. The observed input index is randomized.
#pragma once
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <limits>
#include <string>
namespace geo {
constexpr int V=2048,H=8,D=16,M=32;
enum Code{Independent=0,Hierarchy=1,Assignment=2,Greedy=3};
struct Table {
    int order[H][V];
    int8_t pc[H][V][D];
    explicit Table(const std::string&path="work/"){
        std::ifstream axis(path+"axes",std::ios::binary);
        for(int h=0;h<H;h++){
            axis.seekg(4*V,std::ios::cur);
            axis.read((char*)pc[h],V*D);assert(axis);
        }
        std::ifstream tree(path+"hierarchy",std::ios::binary);
        tree.read((char*)order,sizeof(order));assert(tree);
    }
    static int match(const int score[M][M],int m,int j){
        int u[M+1]={},v[M+1]={},out[M+1]={},pred[M+1]={};
        for(int i=1;i<=m;i++){
            bool used[M+1]={};int d[M+1];
            constexpr int inf=1<<29;
            std::fill(d,d+m+1,inf);
            int k=0;out[0]=i;
            do{
                int a=out[k],step=inf,to=-1;used[k]=true;
                for(int t=1;t<=m;t++)if(!used[t]){
                    int alt=-score[a-1][t-1]-u[a]-v[t];
                    if(alt<d[t]){d[t]=alt;pred[t]=k;}
                    if(d[t]<step){to=t;step=d[t];}
                }
                assert(to>0);
                for(int t=0;t<=m;t++){
                    if(used[t]){u[out[t]]+=step;v[t]-=step;}
                    else d[t]-=step;
                }
                k=to;
            }while(out[k]);
            do{int prev=pred[k];out[k]=out[prev];k=prev;}while(k);
        }
        for(int k=1;k<=m;k++)if(out[k]==j+1)return k-1;
        std::abort();
    }
    template<class Gap,class Uniform>
    int draw(int h,int x,Gap gap,Uniform coin,Code mode=Hierarchy,int m=16)const{
        assert(0<=h&&h<H&&0<=x&&x<V&&gap(x)<0&&m<=M);
        if(mode==Hierarchy){
            double net[2*V];int node=-1;
            for(int i=0;i<V;i++){
                int tok=order[h][i];if(tok==x)node=V+i;
                net[V+i]=gap(tok);
            }
            assert(node>=V);
            for(int i=V-1;i>1;i--)net[i]=net[2*i]+net[2*i+1];
            while(node>1){
                assert(net[node]<0);
                int pair=node^1;
                if(node<4||(net[pair]>0&&coin()*(-net[node])<net[pair])){
                    node=pair;
                    while(node<V){
                        double a=std::max(0.,net[2*node]),b=std::max(0.,net[2*node+1]);
                        assert(a+b>0);
                        node=2*node+int(coin()*(a+b)>=a);
                    }
                    int y=order[h][node-V];assert(gap(y)>0);return y;
                }
                node/=2;
            }
            std::abort();
        }
        double src[V],dst[V],a=0,b=0;
        for(int i=0;i<V;i++){
            auto t=gap(i);
            src[i]=a+=std::max(0.,-double(t));
            dst[i]=b+=std::max(0.,double(t));
        }
        auto sample=[&](const double*p){
            double w=coin()*p[V-1];
            int i=int(std::upper_bound(p,p+V,w)-p);
            assert(i<V);return i;
        };
        if(mode==Independent)return sample(dst);
        // The row to return is hidden from the solver. It remains uniform
        // even when source tokens repeat or several assignments are optimal.
        int j=int(coin()*m);
        int source[M],sink[M];
        for(int i=0;i<m;i++){
            source[i]=(i==j?x:sample(src));sink[i]=sample(dst);
        }
        auto dot=[&](int i,int k){
            auto l=pc[h][source[i]],r=pc[h][sink[k]];
            int s=0;for(int d=0;d<D;d++)s+=l[d]*r[d];
            return s;
        };
        if(mode==Greedy){
            // Prefix of a full greedy bijection. The unneeded suffix of
            // assignments need not be materialized to find partner j.
            int norm[M];
            for(int k=0;k<m;k++){
                int s=0;for(int8_t t:pc[h][sink[k]])s+=int(t)*t;
                norm[k]=s;
            }
            for(int i=0;i<=j;i++){
                int which=i,dist=std::numeric_limits<int>::max();
                for(int k=i;k<m;k++){
                    int s=norm[k]-2*dot(i,k);
                    if(s<dist){dist=s;which=k;}
                }
                std::swap(sink[i],sink[which]);std::swap(norm[i],norm[which]);
            }
            return sink[j];
        }
        int score[M][M];
        for(int i=0;i<m;i++)for(int k=0;k<m;k++)score[i][k]=dot(i,k);
        return sink[match(score,m,j)];
    }
};
}
