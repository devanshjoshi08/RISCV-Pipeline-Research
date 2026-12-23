#include "gauss.hh"
#include <iostream>
#include <iomanip>
#include <cstdlib>
#include <vector>
using namespace cg;
using namespace std;
struct Stat{
    long n=0;
    double s=0,s2=0;
    void put(double x){n++;s+=x;s2+=x*x;}
    double mean()const{return s/n;}
    double se()const{return sqrt(max(0.,s2/n-mean()*mean())/(n-1));}
};
struct Stats{
    Stat accept,scan,draw,mean,second,third,fourth,adjacent,tail,pit;
    vector<unsigned>counts;
    int maxdraws=0;
    Stats(int k):counts(k+1){}
    void add(const Answer&ans,int k,const double *z){
        accept.put(ans.accept);scan.put(ans.scanned);draw.put(ans.draws);
        maxdraws=max(maxdraws,ans.draws);counts[ans.accept]++;
        double a=0,b=0,c=0,d=0,e=0,f=0,g=0;
        for(int i=0;i<=k;i++){
            double x=z[i];
            a+=x;b+=x*x;c+=x*x*x;d+=x*x*x*x;
            if(i)e+=x*z[i-1];
            f+=abs(x)>2.;g+=x<0;
        }
        mean.put(a/(k+1));second.put(b/(k+1));third.put(c/(k+1));fourth.put(d/(k+1));
        adjacent.put(e/k);tail.put(f/(k+1));pit.put(g/(k+1));
    }
    void emit(int which,int k,int n,Mode v,int seed)const{
        cout<<which<<','<<k<<','<<n<<','<<label[v]<<','<<seed<<','<<maxdraws;
        for(auto &s:{accept,scan,draw,mean,second,third,fourth,adjacent,tail,pit})
            cout<<','<<s.mean()<<','<<s.se();
        for(int i=0;i<=8;i++)cout<<','<<(i<=k?counts[i]:0);
        cout<<'\n';
    }
};
double target(double x,int j){return x*.64+.21*sin(x*.67+j*.91);}
double sigma(double x,int j){return 1+.16*cos(x*.13-j*.27);}
double drift(int c,double x,int j){
    double d=(.3+.7*abs(sin(.77*x+.39*j)))*((j&1)?1.:-1.);
    switch(c){
      case 0:return 0;
      case 1:return .08*d;
      case 2:return d;
      case 3:return j%3==1?0:1.8*d;
      case 4:return j%3==0?.2:((x>0)?-2.7:.025);
      default:abort();
    }
}
int main(int argc,char**argv){
    assert(argc==3);
    int n=atoi(argv[1]),seed=atoi(argv[2]);
    cout<<setprecision(11)<<"case,k,n,mode,seed,maxdraws";
    for(auto s:{"accepted","scan","draws","mean","second","third","fourth","adjacent","tail","negative"})cout<<','<<s<<','<<s<<"_se";
    for(int i=0;i<=8;i++)cout<<",t"<<i;
    cout<<'\n';
    for(int test=0;test<=4;test++)for(int k:{1,4,8}){
        Stats hist[]={Stats(k),Stats(k),Stats(k),Stats(k)};
        unsigned base=seed+31337*k+733113*test;
        Random src(base);
        Random streams[]={Random(base+3),Random(base+4),Random(base+5),Random(base+6)};
        for(int i=0;i<n;i++){
            double init=2*src.n(),x=init;
            Path rows;double z=0,sign[9]{},trial[9]{};
            for(int j=0;j<k;j++){
                double d=drift(test,x,j),input=src.n();
                sign[j]=d<0?-1.:1.;
                rows[j]=Step(input*sign[j],abs(d),z);z=rows[j].next();
                x=target(x,j)+sigma(x,j)*(input-d);
                trial[j]=x;
            }
            for(int m=0;m<MODECOUNT;m++){
                auto &r=streams[m];
                auto ans=cg::select(rows,k,r,Mode(m));
                double recovered[9]{},prev=init;
                for(int j=0;j<=k;j++){
                    double mu=target(prev,j),sd=sigma(prev,j);
                    double y=j<ans.accept?trial[j]:mu+sd*(j==ans.accept&&j<k?ans.z*sign[j]:r.n());
                    recovered[j]=(y-mu)/sd;prev=y;
                }
                hist[m].add(ans,k,recovered);
            }
        }
        for(int m=0;m<MODECOUNT;m++)hist[m].emit(test,k,n,Mode(m),seed);
    }
}
