// B=1 rollout engine. Natural CPU double CDF draws for both draft and baseline.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <random>
#include <vector>
using namespace std;
constexpr int H=8,V=2048,N=H*V,M=16;
static mt19937_64 rng;
extern "C" void seed(int s){rng.seed(s);}
double coin(){return ldexp(double(rng()>>12)+.5,-52);}
void prob(const float*s,double*p){
    for(int a=0;a<N;a+=V){
        double hi=*max_element(s+a,s+a+V);
        double m=0;
        for(int i=a;i<a+V;i++)m+=(p[i]=exp(double(s[i])-hi));
        assert(m>0);double inv=1/m;
        for(int i=a;i<a+V;i++)p[i]*=inv;
    }
}
int draw(const double*p,const double*q=nullptr){
    double t=1;
    if(q){t=0;for(int i=0;i<V;i++)t+=max(0.,p[i]-q[i]);assert(t>0);}
    t*=coin();int last=-1;
    for(int i=0;i<V;i++){
        double u=q?max(0.,p[i]-q[i]):p[i];
        if(u>0){last=i;t-=u;if(t<=0)return i;}
    }
    assert(last>=0&&t<1e-10);return last;
}
extern "C" void sample(const float*s,int*x,double*q){
    prob(s,q);
    for(int i=0;i<H;i++)x[i]=draw(q+V*i);
}
struct Step {
    const double*p,*q;
    const int*x;
    double r[2*H];
    double init(const double*P,const double*Q,const int*X){
        p=P;q=Q;x=X;
        for(int i=0;i<H;i++){
            int j=V*i+x[i];assert(q[j]>0);
            r[i+H]=p[j]/q[j];
        }
        for(int i=H-1;i;i--)r[i]=r[2*i]*r[2*i+1];
        return r[1];
    }
    // Conditional replacement. Return inverse likelihood ratio Q/P.
    double partner(int a,int l,int n,int*y){
        assert(r[a]<1);
        if(n==1){
            y[l]=draw(p+V*l,q+V*l);
            int i=l*V+y[l];
            return q[i]/p[i];
        }
        int k=l+n/2;
        double u=r[2*a],v=r[2*a+1];
        if(u>=1)return partner(2*a+1,k,n/2,y)/u;
        if(v>=1)return partner(2*a,l,n/2,y)/v;
        double b=partner(2*a,l,n/2,y);
        double c=partner(2*a+1,k,n/2,y);
        double choose=coin()*(1-u*v);
        double left=(1-u)*max(0.,v-b)/(1-b);
        double right=(1-v)*max(0.,u-c)/(1-c);
        assert(left+right<=1-u*v+1e-12);
        if(choose<left){copy(x+k,x+l+n,y+k);return b/v;}
        if(choose<left+right){copy(x+l,x+k,y+l);return c/u;}
        return b*c;
    }
    bool correction(double z,int*y){
        double a=r[1];
        if(a>=1 || z<=0 || coin()*(1-z*a)>=z*(1-a))return false;
        copy(x,x+H,y);
        double t=partner(1,0,H,y);
        assert(t>=0&&t<1);
        return coin()*z*(1-t)<z-t;
    }
    bool reject(double z,int*y,int&trials){
        while(coin()<z){
            double ratio=1;
            ++trials;
            for(int i=0;i<H;i++){
                y[i]=draw(p+i*V);int j=i*V+y[i];ratio*=q[j]/p[j];
            }
            if(coin()*z>ratio)return true;
        }
        return false;
    }
    bool independent(int*y){
        bool stop=false;
        for(int i=0;i<H;i++)if(coin()>=r[i+H]){y[i]=draw(p+V*i,q+V*i);stop=true;}else y[i]=x[i];
        return stop;
    }
};
static double target[(M+1)*N];
// mode 0 independent. 1 joint. 2 backward bounded. 3 backward rejection.
extern "C" int verify(int mode,int k,const float*s,const int*x,const double*q,int*y,int*trials){
    assert(k>=0&&k<=M);*trials=0;
    Step a[M];double z[M+1]={1};
    for(int i=0;i<k;i++){
        prob(s+i*N,target+i*N);
        double r=a[i].init(target+i*N,q+i*N,x+i*H);
        z[i+1]=min(1.,z[i]*r);
        if(mode==0&&a[i].independent(y))return i;
        if(mode==1&&coin()>=r){copy(x+i*H,x+(i+1)*H,y);a[i].partner(1,0,H,y);return i;}
    }
    if(mode>=2&&coin()>=z[k]){
        for(int i=k-1;i>=0;i--){
            assert(z[i+1]<1);
            if(mode==2?a[i].correction(z[i],y):a[i].reject(z[i],y,*trials))return i;
        }
        abort();
    }
    sample(s+k*N,y,target+k*N);return k;
}
constexpr int TICK=1<<24;
void unpack(const int*cdf,double*p){
    for(int i=0;i<N;i++){
        int w=cdf[i]-(i%V?cdf[i-1]:0);
        assert(w>=0&&w<=TICK&&((i+1)%V||cdf[i]==TICK));
        p[i]=w/double(TICK);
    }
}
static double draft[M*N];
extern "C" int tickets(int mode,int k,const int*p,const int*x,const int*q,int*y,int*trials){
    assert(k>=0&&k<=M);*trials=0;
    Step a[M];double z[M+1]={1};
    for(int i=0;i<k;i++){
        unpack(p+i*N,target+i*N);
        unpack(q+i*N,draft+i*N);
        double r=a[i].init(target+i*N,draft+i*N,x+i*H);
        z[i+1]=min(1.,z[i]*r);
        if(mode==0&&a[i].independent(y))return i;
        if(mode==1&&coin()>=r){copy(x+i*H,x+(i+1)*H,y);a[i].partner(1,0,H,y);return i;}
    }
    if(mode>=2&&coin()>=z[k]){
        for(int i=k-1;i>=0;i--){
            assert(z[i+1]<1);
            if(mode==2?a[i].correction(z[i],y):a[i].reject(z[i],y,*trials))return i;
        }
        abort();
    }
    unpack(p+k*N,target+k*N);
    for(int i=0;i<H;i++)y[i]=draw(target+k*N+i*V);
    return k;
}
int mass(const int*cut,int i){return cut[i]-(i%V?cut[i-1]:0);}
int locate(const int*cut){return int(upper_bound(cut,cut+V,int(rng()>>40))-cut);}
extern "C" int sparse(int mode,int k,const int*p,const int*x,const int*q,int*y,int*trials){
    assert(0<=k&&k<=M);*trials=0;
    double r[M],z[M+1]={1};
    for(int i=0;i<k;i++){
        const int *a=p+i*N,*b=q+i*N,*u=x+i*H;
        r[i]=1.;
        if(mode==0){
            bool stop=false;
            for(int h=0;h<H;h++){
                int j=h*V+u[h];int d=mass(b,j);assert(d>0);
                if(coin()*d<mass(a,j))y[h]=u[h];
                else{
                    double *pm=target+h*V,*qm=draft+h*V;
                    for(int t=0;t<V;t++){pm[t]=mass(a,h*V+t);qm[t]=mass(b,h*V+t);}
                    stop=true;y[h]=draw(pm,qm);
                }
            }
            if(stop)return i;
            continue;
        }
        for(int h=0;h<H;h++){
            int j=h*V+u[h],d=mass(b,j);assert(d>0);
            r[i]*=double(mass(a,j))/d;
        }
        z[i+1]=min(1.,r[i]*z[i]);
        if(mode==4&&coin()>=r[i]){
            for(;;){
                double t=1;(*trials)++;
                for(int h=0;h<H;h++){
                    y[h]=locate(a+h*V);
                    int j=h*V+y[h];t*=double(mass(b,j))/mass(a,j);
                }
                if(coin()>t)return i;
            }
        }
        if(mode==1&&coin()>=r[i]){
            unpack(a,target);unpack(b,draft);Step c;c.init(target,draft,u);
            copy(u,u+H,y);c.partner(1,0,H,y);return i;
        }
    }
    if((mode==2||mode==3)&&coin()>=z[k]){
        for(int i=k-1;i>=0;i--){
            assert(z[i+1]<1);
            auto a=p+i*N,b=q+i*N;
            if(mode==2){
                if(r[i]>=1||!z[i]||coin()*(1-z[i+1])>=z[i]*(1-r[i]))continue;
                unpack(a,target);unpack(b,draft);Step c;c.init(target,draft,x+i*H);
                copy(x+i*H,x+(i+1)*H,y);
                double t=c.partner(1,0,H,y);
                if(coin()*z[i]*(1-t)<z[i]-t)return i;
            }else{
                while(coin()<z[i]){
                    double t=1;(*trials)++;
                    for(int h=0;h<H;h++){
                        y[h]=locate(a+h*V);
                        int j=h*V+y[h];t*=double(mass(b,j))/mass(a,j);
                    }
                    if(coin()*z[i]>t)return i;
                }
            }
        }
        abort();
    }
    for(int h=0;h<H;h++)y[h]=locate(p+k*N+h*V);
    return k;
}
