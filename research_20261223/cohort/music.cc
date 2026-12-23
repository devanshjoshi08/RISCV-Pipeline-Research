// Independently recover observed token masses and check seeded draws.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <vector>
using namespace std;
constexpr int T=40,N=32,B=8,V=2048;
struct File{
    ifstream f;
    File(string path,int k):f("frontier/music/work/"+path,ios::binary){
        int dims[5];f.read((char*)dims,20);assert(f&&dims[0]==T&&dims[1]==N&&dims[2]==B&&dims[3]==V&&dims[4]==k);
    }
    template<typename X>void get(X*dst,int n){assert(f.read((char*)dst,sizeof(X)*n));}
};
struct Info{double mass,top;int draw;};
Info row(File&f,int k,int id,double u){
    array<float,V> vals;f.get(vals.data(),V);
    if(id==V)return {0,0,V};
    assert(id>=0&&id<V);
    double cut=-INFINITY;
    if(k){
        auto a=vals;nth_element(a.begin(),a.end()-k,a.end());
        cut=a[V-k];
    }
    auto m=*max_element(vals.begin(),vals.end());
    long double total=0,lower=0;
    double ref=0,weight[V];
    for(int i=0;i<V;i++){
        assert(isfinite(vals[i]));
        weight[i]=vals[i]>=cut?exp(double(vals[i])-double(m)):0.;
        ref+=weight[i];total+=weight[i];if(i<id)lower+=weight[i];
    }
    int draw=-1;
    if(u>0){
        double b=u*ref;
        for(int i=0;i<V;i++)if((b-=weight[i])<=0){draw=i;break;}
        assert(draw==id);
        assert(u*total>lower-1e-11&&u*total<lower+weight[id]+1e-11);
    }
    return {double(weight[id]/total),double(1/total),draw};
}
int main(){
    cout<<"panel,draft,lane,t,first,independent,joint,log_ratio\n"<<setprecision(17);
    for(int k:{0,50}){
        string tag=k?"k50":"run";
        File ids(tag+".ids",k),target(tag+".p.logits",k);
        vector<mt19937_64> rng;
        for(int i=0;i<N;i++)rng.emplace_back((k?11377:48117)+i*1178189);
        static int chosen[T][N][B];
        static double prob[T][N][B];
        for(int t=0;t<T;t++)for(int i=0;i<N;i++)for(int h=0;h<B;h++){
            int &x=chosen[t][i][h];ids.get(&x,1);
            bool pad=t<h/2;assert((x==V)==pad);
            double u=pad?0:((rng[i]()>>12)+.5)*0x1p-52;
            double p=row(target,k,x,u).mass;
            assert(pad||p>0);prob[t][i][h]=p;
        }
        for(string mode:{"w4","w6","w8","late","early"}){
            File source(tag+"."+mode+".logits",k);
            for(int t=0;t<T;t++)for(int i=0;i<N;i++){
                double first=0,ind=1;long double joint=1;
                for(int h=0;h<B;h++){
                    double q=row(source,k,chosen[t][i][h],0).mass;
                    if(t<8)continue;
                    double v=q/prob[t][i][h];ind*=min(1.,v);joint*=v;
                    if(h==0)first=v;
                }
                if(t<8)continue;
                cout<<tag<<','<<mode<<','<<i<<','<<t<<','<<first<<','<<ind<<','<<min(1.L,joint)<<','<<log(joint)<<'\n';
            }
            assert(source.f.peek()==EOF);
        }
        assert(ids.f.peek()==EOF&&target.f.peek()==EOF);
    }
}
