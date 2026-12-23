#include "product.hh"
#include <iostream>
#include <iomanip>
#include <fstream>
#include <algorithm>
#include <chrono>
#include <string>
#include <numeric>
using namespace std;
using namespace pc;
constexpr int Streams=32,T=40,G=8;
struct File{
    ifstream f;
    File(const string&key):f("frontier/music/work/"+key,ios::binary){
        int vals[5];get(vals,5);assert(vals[0]==T&&vals[1]==Streams&&vals[2]==B&&vals[3]==V&&vals[4]==0);
    }
    template<class X>void get(X*dst,int n){assert(f.read((char*)dst,sizeof(X)*n));}
};
template<bool prior,Method m> Result dispatch(const Row*base,int k,RNG&r){return verify<prior,m>(base,k,r);}
using Func=Result(const Row*,int,RNG&);
#define CHOICES(x) dispatch<x,HEADS>,dispatch<x,JOINT>,dispatch<x,GLOBAL>,dispatch<x,BLOCK>,dispatch<x,EAGER>,dispatch<x,STOP>
static Func* methods[]={CHOICES(false),CHOICES(true)};
struct Job{int id,lane,k,rep;};
using u64=uint64_t;
static int replay(const float*a,double u){
    float top=*max_element(a,a+V);double sum=0;
    double p[V];
    for(int i=0;i<V;i++)sum+=(p[i]=exp(double(a[i])-top));
    u*=sum;
    for(int i=0;i<V;i++)if((u-=p[i])<=0)return i;
    abort();
}
static inline void sync_clock(){asm volatile("dsb ish\nisb":::"memory");}
int main(int argc,char**argv){
    assert(argc==5);int width=atoi(argv[1]),draws=atoi(argv[2]),reps=atoi(argv[3]),seed=atoi(argv[4]);
    assert(width==6||width==8);
    string tag="draft"+to_string(width);
    File src(tag+".q.logits"),dst(tag+".p.logits"),xs(tag+".ids"),warm("run.ids");
    mt19937_64 order(seed);
    vector<RNG> lanes;
    for(int i=0;i<Streams;i++)lanes.emplace_back((width==6?64739:85577)+i*1178189);
    vector<Result> ans(draws);
    vector<Row> block(G*Streams);
    printf("width,base,lane,k,method,prior,rep,count,accepted,corrections,changed,surplus,target,passes,visits,max_passes,checksum,ns\n");
    for(int begin=0;begin<T;begin+=G){
        for(int j=0;j<G;j++)for(int i=0;i<Streams;i++){
            Row&r=block[i*G+j];
            for(int h=0;h<B;h++){
                array<float,V> a,b;int x=0;
                src.get(b.data(),V);dst.get(a.data(),V);xs.get(&x,1);
                int token=j+begin<h/2?V:replay(b.data(),lanes[i]());
                if(!begin){int w;warm.get(&w,1);assert(x==w);continue;}
                assert(token==x);
                r.heads[h].setup(a.data(),b.data(),x);
            }
            if(begin)r.finish();
        }
        if(!begin)continue;
        vector<Job> jobs;
        for(int rep=0;rep<reps;rep++)for(int id=0;id<2*NM;id++)for(int i=0;i<Streams;i++)for(int k:{4,8})jobs.push_back({id,i,k,rep});
        shuffle(jobs.begin(),jobs.end(),order);
        for(auto [id,i,k,rep]:jobs){
            int method=id%NM;auto fn=methods[id];
            RNG rng((u64(seed)<<32)+method+NM*(i+Streams*(k+9*(begin+T*rep))));
            Row*start=block.data()+i*G;
            sync_clock();auto t0=chrono::steady_clock::now();sync_clock();
            for(int x=0;x<draws;x++)ans[x]=fn(start,k,rng);
            sync_clock();auto t1=chrono::steady_clock::now();
            auto dt=chrono::duration_cast<chrono::nanoseconds>(t1-t0).count();
            u64 code=0;
            int passed=0,fix=0,changes=0,extra=0,total=0,trials=0,maxtrial=0,reads=0;
            for(auto&v:ans){
                passed+=v.accepted;extra+=v.c.residual;total+=v.c.target;reads+=v.c.visited;
                trials+=v.c.retries;maxtrial=max<int>(maxtrial,v.c.retries);
                code=(code+v.accepted)*93428713;
                if(v.accepted==k)continue;
                auto &r=start[v.accepted];++fix;int nc=0;double score=0,carry=0;
                for(int j=0;j<B;j++){
                    int y=v.y[j];assert(0<=y&&y<V);code=code*78511+y;
                    auto &h=r.heads[j];score+=log(h.p[y]/h.q[y]);
                    if(h.x!=y){
                        ++nc;
                        if(method!=GLOBAL&&method!=STOP)assert(h.p[y]>h.q[y]&&h.q[h.x]>h.p[h.x]);
                    }
                }
                if(method==BLOCK||method==STOP||method==EAGER)
                    for(int t=0;t<v.accepted;t++)carry=min(0.,carry+start[t].ell[1]);
                if(method!=HEADS)assert(score+carry>-1e-12);
                if(method==JOINT||method==HEADS)assert(nc==int(v.c.residual));
                assert(nc);changes+=nc;
            }
            printf("%d,%d,%d,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%llu,%lld\n",width,begin,i,k,labels[method],id>=NM,rep,draws,passed,fix,changes,extra,total,trials,reads,maxtrial,code,dt);
        }
        fflush(stdout);
    }
    assert(src.f.peek()==EOF&&dst.f.peek()==EOF&&xs.f.peek()==EOF);
}
