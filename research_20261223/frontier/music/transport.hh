#pragma once
#include "decoder.hh"
namespace transport {
using Tokens=array<int,H>;
struct Axes {
    struct Row {int order[V]; int8_t quant[V][16];};
    Row e[H];int order[H][V],rank[H][V];
    Axes(){ifstream f("work/axes",ios::binary);f.read((char*)e,sizeof(e));assert(f);ifstream g("work/hierarchy",ios::binary);g.read((char*)order,sizeof(order));assert(g);for(int h=0;h<H;h++)for(int i=0;i<V;i++)rank[h][order[h][i]]=i;}
};
struct Cdf {
    double cut[V];
    void build(const double*p,const double*q=nullptr,const int*order=nullptr){
        double z=0;
        for(int i=0;i<V;i++){
            int j=order?order[i]:i;
            z+=q?max(0.,p[j]-q[j]):p[j];cut[i]=z;
        }
        if(z>0)for(auto&t:cut)t/=z;
    }
    int get(double u)const {
        assert(u>=0&&u<1);
        auto t=upper_bound(cut,cut+V,u)-cut;assert(t<V);return t;
    }
};
static int top=0;
struct Categorical {
    double mass[V];
    Cdf draw;
    void set(const float*s){
        double m=*max_element(s,s+V),den=0;
        float c=-INFINITY;
        if(top){array<float,V> v;copy_n(s,V,v.begin());nth_element(v.begin(),v.begin()+top-1,v.end(),greater<float>());c=v[top-1];}
        for(int i=0;i<V;i++)den+=(mass[i]=s[i]>=c?exp(double(s[i])-m):0);
        for(auto&x:mass)x/=den;
        draw.build(mass);
    }
};
struct Law {
    Categorical h[H];
    void set(const float*s){for(int j=0;j<H;j++)h[j].set(s+V*j);}
    double operator()(int j,int x)const{return h[j].mass[x];}
    double mass(const Tokens&x)const{double t=1;for(int j=0;j<H;j++)t*=(*this)(j,x[j]);return t;}
};
struct Sampler {
    mt19937_64 gen;
    Sampler(uint64_t seed):gen(seed){}
    double coin(){return ldexp(double(gen()>>12)+.5,-52);}
    Tokens sample(const Law&l){Tokens x;for(int j=0;j<H;j++)x[j]=l.h[j].draw.get(coin());return x;}
};
struct Context {
    Law p,q;
    Cdf source[H],sink[H],ordered[H];
    double lo[H][V],hi[H][V],net[H][V*2];
    void init(const float*a,const float*b,const Axes&ax){
        p.set(a);q.set(b);
        for(int j=0;j<H;j++){
            auto pp=p.h[j].mass,qq=q.h[j].mass;auto order=ax.e[j].order;
            source[j].build(qq,pp);
            sink[j].build(pp,qq);
            for(int i=0;i<V;i++){
                int k=ax.order[j][i];net[j][V+i]=pp[k]-qq[k];
            }
            for(int i=V-1;i>=1;i--)net[j][i]=net[j][2*i]+net[j][2*i+1];
            Cdf res;res.build(qq,pp,order);
            ordered[j].build(pp,qq,order);
            for(int i=0;i<V;i++){
                lo[j][order[i]]=i?res.cut[i-1]:0;
                hi[j][order[i]]=res.cut[i];
            }
        }
    }
};
// Unit-capacity square assignment. Costs can include ties.
// The sampler hides which row is the observed source.
constexpr int M=16;
inline int assignment(const double cost[M][M],int m,int row){
    double u[M+1]={},v[M+1]={};
    int out[M+1]={},from[M+1]={};
    for(int i=1;i<=m;i++){
        out[0]=i;int j=0;bool seen[M+1]={};
        double d[M+1];fill(d,d+m+1,INFINITY);
        do{
            seen[j]=true;int a=out[j],next=-1;
            double delta=INFINITY;
            for(int r=1;r<=m;r++)if(!seen[r]){
                double t=cost[a-1][r-1]-u[a]-v[r];
                if(t<d[r]){d[r]=t;from[r]=j;}
                if(d[r]<delta){delta=d[r];next=r;}
            }
            assert(next>0);
            for(int r=0;r<=m;r++)if(seen[r]){u[out[r]]+=delta;v[r]-=delta;}else d[r]-=delta;
            j=next;
        }while(out[j]);
        do{int r=from[j];out[j]=out[r];j=r;}while(j);
    }
    for(int i=1;i<=m;i++)if(out[i]==row+1)return i-1;
    abort();
}
enum class Mode {global,tree,pc1,full4,full8,full16,pc4,pc16,random16,hier,mini8};
static const char* names[]={"global","tree","pc1","full4","full8","full16","pc4","pc16","random16","hier","mini8"};
struct Residual {
    const Ends&m;
    const Axes&ax;
    const Context&c;
    Mode mode;
    const Tokens&x;
    Sampler s;
    double r[2*H];
    Residual(const Ends&m,const Axes&ax,const Context&c,Mode mode,const Tokens&x,uint64_t seed):
        m(m),ax(ax),c(c),mode(mode),x(x),s(seed){
        for(int j=0;j<H;j++)r[H+j]=c.p(j,x[j])/c.q(j,x[j]);
        for(int i=H-1;i>0;i--)r[i]=r[2*i]*r[2*i+1];
        assert(r[1]<1);
    }
    int leaf(int h){
        assert(c.q(h,x[h])>c.p(h,x[h]));
        if(mode==Mode::tree)return c.sink[h].get(s.coin());
        if(mode==Mode::pc1){
            double a=c.lo[h][x[h]],b=c.hi[h][x[h]];
            return ax.e[h].order[c.ordered[h].get(min(nextafter(1.,0.),a+s.coin()*(b-a)))];
        }
        if(mode==Mode::hier){
            // net=target-source on each subtree. At a surplus source,
            // transfer only the part matched by the sibling's deficit.
            const double *net=c.net[h];
            int node=V+ax.rank[h][x[h]];
            while(node>1){
                assert(net[node]<0);
                int sibling=node^1;
                if(node<=3 || (net[sibling]>0&&s.coin()*(-net[node])<net[sibling])){
                    node=sibling;
                    while(node<V){
                        double a=max(0.,net[2*node]),b=max(0.,net[2*node+1]);
                        assert(a+b>0);node=node*2+(s.coin()*(a+b)>=a);
                    }
                    return ax.order[h][node-V];
                }
                node/=2;
            }
            abort();
        }
        int n=mode==Mode::full4?4:(mode==Mode::full8||mode==Mode::mini8)?8:16;
        int j=s.gen()&(n-1);
        int source[M],sink[M];
        for(int i=0;i<n;i++){
            source[i]=i==j?x[h]:c.source[h].get(s.coin());
            sink[i]=c.sink[h].get(s.coin());
        }
        if(mode==Mode::random16)return sink[j];
        int dim=mode==Mode::pc4?4:(mode==Mode::pc16||mode==Mode::mini8)?16:D;
        double cost[M][M];
        for(int i=0;i<n;i++)for(int k=0;k<n;k++){
            if(dim==D){
                auto a=m.emb[h].data()+D*source[i],b=m.emb[h].data()+D*sink[k];
                // Squared distance assignment differs only by separable terms.
                cost[i][k]=-cblas_sdot(D,a,1,b,1);
            }else{
                auto a=ax.e[h].quant[source[i]],b=ax.e[h].quant[sink[k]];int t=0;
                for(int z=0;z<dim;z++)t+=a[z]*b[z];
                cost[i][k]=-double(t);
            }
        }
        return sink[assignment(cost,n,j)];
    }
    double partner(int i,int start,int n,Tokens&y){
        assert(r[i]<1);
        if(n==1){
            int j=leaf(start);y[start]=j;
            double t=c.q(start,j)/c.p(start,j);assert(t<1);return t;
        }
        int k=start+n/2;double a=r[2*i],b=r[2*i+1];
        if(a>=1)return partner(2*i+1,k,n/2,y)/a;
        if(b>=1)return partner(2*i,start,n/2,y)/b;
        double u=partner(2*i,start,n/2,y),v=partner(2*i+1,k,n/2,y);
        double l=(1-a)*max(0.,b-u)/(1-u),w=(1-b)*max(0.,a-v)/(1-v);
        double t=s.coin()*(1-a*b);
        if(t<l){copy_n(x.begin()+k,n/2,y.begin()+k);return u/b;}
        if(t<l+w){copy_n(x.begin()+start,n/2,y.begin()+start);return v/a;}
        return u*v;
    }
    Tokens draw(){
        if(mode==Mode::global){
            while(true){Tokens t=s.sample(c.p);if(s.coin()>c.q.mass(t)/c.p.mass(t))return t;}
        }
        Tokens y=x;double t=partner(1,0,H,y);
        assert(t<1&&abs(t-c.q.mass(y)/c.p.mass(y))<1e-10);
        return y;
    }
};
}
