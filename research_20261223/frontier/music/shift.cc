#include "leaf.hh"
#include <array>
#include <cmath>
#include <cstring>
#include <random>
#include <vector>
using namespace std;
namespace shift {
using geo::H;using geo::V;
constexpr int N=H*V,T=1<<24;
using X=array<int,H>;
enum Method {Heads=0,Tree=1,Global=2,Shared=3,Fresh=4};
using CDF=array<int,N>;
struct Random {
    mt19937_64 state;
    double operator()(){return ldexp(double(state()>>12)+.5,-52);}
};
int weight(const int*c,int j){return c[j]-(j%V?c[j-1]:0);}
int sample(const int*c,Random&r){
    return int(upper_bound(c,c+V,int(r.state()>>40))-c);
}
X direct(const int*c,Random&r,const double*noise=nullptr){
    X x;
    for(int h=0;h<H;h++){
        int start=h*V;
        if(!noise)x[h]=sample(c+start,r);
        else{
            int best=-1;double score=-1;
            for(int i=start;i<start+V;i++){
                double a=noise[i]*weight(c,i);
                if(a>score){score=a;best=i;}
            }
            assert(best>=0);x[h]=best-start;
        }
        assert(weight(c,start+x[h])>0);
    }
    return x;
}
struct Slot {CDF q;X x;};
struct Trial {
    int w,verify,refresh,geometry,include_refresh,n,samples=0;
    vector<Slot> slots;
    vector<double> common;
    Random tail,roll,move;
    int64_t tally[9];
    geo::Table table;
    X last;
    int at,end;
    const double* shared(int pos){return common.empty()?nullptr:common.data()+N*pos;}
    void init(int seed,int width,int main,int rest,int leaf,int revise,int length,const int*c,const int*known,int*input){
        w=width;verify=main;refresh=rest;geometry=leaf;include_refresh=revise;at=0;end=length;
        fill_n(tally,9,0);slots.resize(w);
        tail.state.seed(seed);roll.state.seed(seed+1);move.state.seed(seed+2);
        common.clear();
        if(refresh==Shared){
            Random z;z.state.seed(seed+3);common.resize(N*end);
            for(auto&a:common)a=-1/log(z());
        }
        copy_n(known,H,last.begin());
        for(int j=0;j<w;j++){
            copy_n(c,N,slots[j].q.begin());slots[j].x=direct(c,tail,shared(j));
        }
        prepare(input);
    }
    void prepare(int*z){
        n=min(w,end-at);
        copy(last.begin(),last.end(),z);
        for(int i=1;i<w;i++){
            if(i<n)copy_n(slots[i-1].x.begin(),H,z+i*H);
            else fill_n(z+i*H,H,V);
        }
    }
    X step(const Slot&a,const int*p,int method,Random&r,int geom){
        const X&x=a.x;const int*q=a.q.data();
        double rate[H*2];
        for(int i=0;i<H;i++){
            int j=i*V+x[i],d=weight(q,j);assert(d>0);
            rate[H+i]=double(weight(p,j))/d;
        }
        for(int i=H-1;i>0;i--)rate[i]=rate[i*2]*rate[2*i+1];
        if(method!=Heads&&r()<rate[1])return x;
        if(method==Global){
            while(true){
                ++tally[7];X y=direct(p,r);
                double s=1;
                for(int k=0;k<H;k++){
                    int j=k*V+y[k];s*=double(weight(q,j))/weight(p,j);
                }
                if(r()>s)return y;
            }
        }
        X y=x;
        auto leaf=[&](int h){
            ++tally[8];
            auto delta=[&](int k){int j=h*V+k;return weight(p,j)-weight(q,j);};
            int b=table.draw(h,x[h],delta,[&](){return r();},geo::Code(geom),geom==geo::Greedy?32:16);
            assert(delta(b)>0);return b;
        };
        if(method==Heads){for(int i=0;i<H;i++)if(r()>=rate[H+i])y[i]=leaf(i);return y;}
        auto force=[&](auto&& self,int i,int start,int len)->double{
            assert(rate[i]<1);
            if(len==1){
                y[start]=leaf(start);int j=start*V+y[start];
                return double(weight(q,j))/weight(p,j);
            }
            int mid=start+len/2;
            double a=rate[i*2],b=rate[i*2+1];
            if(a>=1)return self(self,2*i+1,mid,len/2)/a;
            if(b>=1)return self(self,2*i,start,len/2)/b;
            double u=self(self,2*i,start,len/2),v=self(self,2*i+1,mid,len/2);
            double left=(1-a)*max(0.,b-u)/(1-u),right=(1-b)*max(0.,a-v)/(1-v);
            double z=r()*(1-a*b);
            if(z<left){copy_n(x.begin()+mid,len/2,y.begin()+mid);return u/b;}
            if(z<left+right){copy_n(x.begin()+start,len/2,y.begin()+start);return v/a;}
            return u*v;
        };
        assert(method==Tree);
        double inv=force(force,1,0,H);
        assert(inv<1&&x!=y);return y;
    }
    int advance(const int*p,int*input){
        int first=n;
        ++tally[0];tally[1]+=n;
        for(int i=0;i<n;i++){
            auto &s=slots[i];
            last=step(s,p+i*N,verify,roll,geometry);
            if(last!=s.x){
                ++tally[2];first=i;
                for(int h=0;h<H;h++)tally[3]+=int(last[h]!=s.x[h]);
                break;
            }
        }
        int count=min(n,first+1);
        for(int i=count;i<n;i++){
            auto&s=slots[i];auto&b=slots[i-count];auto a=p+i*N;
            b.x=(refresh==Shared||refresh==Fresh)?direct(a,tail,shared(at+i)):step(s,a,refresh,move,include_refresh?geometry:0);
            tally[4]++;tally[5]+=int(b.x!=s.x);
            for(int h=0;h<H;h++)tally[6]+=int(b.x[h]!=s.x[h]);
            copy_n(a,N,b.q.begin());
        }
        at+=count;
        if(at<end){
            auto a=p+(n-1)*N;
            for(int i=n-count;i<min(w,end-at);i++){
                auto&s=slots[i];s.x=direct(a,tail,shared(at+i));
                copy_n(a,N,s.q.begin());
            }
            prepare(input);
        }
        return count;
    }
};
Trial t;
}
extern "C" void begin_shift(int seed,int width,int check,int refresh,int geom,int revise,int n,int*c,int*last,int*input){
    shift::t.init(seed,width,check,refresh,geom,revise,n,c,last,input);
}
extern "C" int advance_shift(int*p,int*input){return shift::t.advance(p,input);}
extern "C" void status_shift(int64_t*s){copy_n(shift::t.tally,9,s);}
