// Correctness and work screen only. No timing inference from the full reference.
#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>
#include <vector>
#include <array>
#include <algorithm>
#include <iostream>
#include <fstream>
#include <numeric>
#include <cstdint>
#include <bit>
#include <set>
#include <cmath>
#include <cassert>
#include <limits>
#include <string>
using namespace std;
using FU=vector<float>;using VI=vector<int>;using U=uint64_t;
enum Method {Greedy, Full, Top, Nucleus, Minp, Count};
const char* labels[]={"greedy","full","top50","nucleus","minp"};
constexpr double tau=1.25, mass=.95, rel=.05;
constexpr int K=50;
U mix(U x){
 x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
 x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);
}
double gumbel(U key,int i){
 double u=ldexp(double(mix(key^U(i))>>12)+0.5,-52);
 return -log(-log(u));
}
int take(ifstream&f){int x;f.read((char*)&x,4);assert(f);return x;}
double norm(const float* x,int n){double s=0;for(int i=0;i<n;i++)s+=double(x[i])*x[i];return sqrt(s);}
struct State {
 int parent,id,depth=0;
 VI children,idx;
 vector<double> error;
 // Lazily sorted dense vocab. The first element wins deterministic ties.
 VI sorted;
 array<int,Count> length{};
 bool sorted_once=false;
};
struct Panel{
 int D,V,N,B,ctx,len,active;bool extra=false;
 string name,shape;
 vector<State> a;
 vector<VI> context;
 FU w,x,dense,sp;
 vector<double> wn;
 VI witness,index;
 int unique_tree=0;
 int row(int id){int r=index[id];assert(r>=0&&witness[r]==id);return r;}
 double exact(int i,int tok){return tau*dense[size_t(i)*V+tok];}
 double sparse(int i,int k){return tau*sp[size_t(i)*witness.size()+k];}
 void load(){
    string path="frontier/select/";
    ifstream input(path+(name=="smol"?"contexts.txt":"qcontexts.txt"));
    string label;int k;
    while(input>>label>>k){auto&c=context.emplace_back(k);for(int&v:c)assert(input>>v);}
    assert(context.size()==8);
    ifstream tab(path+(name=="smol"?"cache/weights.tsv":"cache/q.weights.tsv"));long offset=0,items=0;
    while(tab>>label>>offset>>items)if(label=="model.embed_tokens.weight")break;
    assert(label=="model.embed_tokens.weight"&&items==long(D)*V);
    ifstream f(name=="smol"?"frontier/select/cache/model.safetensors":"scratch/traces/frontier_select/qwen.safetensors",ios::binary);
    f.seekg(offset);w.resize(items);wn.resize(V);vector<uint16_t> block(D*256);
    for(int id=0;id<V;id+=256){
       int n=min(V-id,256);assert(f.read((char*)block.data(),n*D*2));
       for(int j=0;j<n*D;j++)w[id*D+j]=bit_cast<float>(uint32_t(block[j])<<16);
       for(int j=0;j<n;j++)wn[id+j]=norm(w.data()+(id+j)*D,D);
    }
 }
 void read_tree(ifstream&f){
    ctx=take(f);len=take(f);assert(ctx>=0&&ctx<8&&len<=(int)context[ctx].size());
    a.clear();a.resize(N);x.resize(N*D);index.assign(V,-1);witness.clear();
    auto append=[&](int id){
       assert(id>=0&&id<V);
       if(index[id]<0){index[id]=int(witness.size());witness.push_back(id);}
    };
    for(int i=0;i<N;i++){
       auto& s=a[i];s.parent=take(f);s.id=take(f);assert(f.read((char*)&x[i*D],4*D));
       if(i==0){assert(s.parent==-1&&s.id==context[ctx][len-1]);continue;}
       int j=s.parent;assert(j>=0&&j<i);s.depth=a[j].depth+1;
       for(int c:a[j].children)assert(a[c].id!=s.id);
       a[j].children.push_back(i);append(s.id);a[j].idx.push_back(row(s.id));
    }
    unique_tree=witness.size();for(int j=0;j<len;j++)append(context[ctx][j]);
    int n=witness.size();FU gathered(n*D);
    for(int j=0;j<n;j++)copy_n(w.data()+witness[j]*D,D,gathered.data()+j*D);
    dense.resize(size_t(N)*V);sp.resize(N*n);
    cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,N,V,D,1,x.data(),D,w.data(),D,0,dense.data(),V);
    cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,N,n,D,1,x.data(),D,gathered.data(),D,0,sp.data(),n);
    // Under round to nearest, standard-dot error for both computed scores.
    // No overflow, underflow or reduced-precision products are assumed.
    double budget=(2*D+2)*0x1p-24;budget=2*tau*budget/(1-budget);
    active=0;
    for(int i=0;i<N;i++){
       auto& s=a[i];active+=!s.children.empty();double h=norm(x.data()+i*D,D);
       for(int k=0;k<n;k++){
          double gap=budget*h*wn[witness[k]]+1e-8;
          s.error.push_back(gap);
          assert(fabs(sparse(i,k)-exact(i,witness[k]))<=gap);
       }
    }
 }
 void rank(int i){
    auto&s=a[i];if(s.sorted_once)return;s.sorted_once=true;
    auto& t=s.sorted;t.resize(V);iota(t.begin(),t.end(),0);
    sort(t.begin(),t.end(),[&](int l,int r){
       double x=exact(i,l),y=exact(i,r);return x>y||(x==y&&l<r);
    });
    double mx=exact(i,t[0]),total=0;int z=0;
    for(int v:t){double u=exp(exact(i,v)-mx);total+=u;z+=u>=rel;}
    double prefix=0;int p=0;
    while(prefix<mass*total&&p<V)prefix+=exp(exact(i,t[p++])-mx);
    s.length={1,V,K,p,z};
 }
 static bool better(double z,int t,double best,int winner){return z>best||(z==best&&t<winner);}
 // This reference forms exact retained prefixes using every output logit.
 int winner(int i,Method mode,U seed){
    rank(i);auto&s=a[i];if(mode==Greedy)return s.sorted[0];
    double best=-INFINITY;int tok=-1;U key=mix(seed+s.depth);
    for(int j=0;j<s.length[mode];j++){
       int t=s.sorted[j];double val=exact(i,t)+gumbel(key,t);
       if(better(val,t,best,tok)){tok=t;best=val;}
    }
    assert(tok>=0);return tok;
 }
 struct Keep{int count=0;vector<unsigned char> yes;};
 Keep verify(Method mode,U seed,int variant){
    // 0 = sibling exact, 1 = union exact, 2 = union + context exact,
    // 3 = union + context independently computed with outward intervals.
    Keep result{0,vector<unsigned char>(N)};result.yes[0]=true;
    bool guard=variant==3;int n=variant==1?unique_tree:witness.size();
    for(int i=0;i<N;i++)if(result.yes[i]){
       result.count++;auto&s=a[i];if(s.children.empty())continue;
       U key=mix(seed+s.depth);
       vector<double> noise(n);
       if(mode!=Greedy)for(int j=0;j<n;j++)noise[j]=gumbel(key,witness[j]);
       for(int c:s.children){
          int t=a[c].id,k=row(t);
          double hi=guard?sparse(i,k)+s.error[k]:exact(i,t);
          int above=0;double sum=0;
          bool ok=true;
          auto observe=[&](int j){
             if(j==k)return;
             int v=witness[j];double lo=guard?sparse(i,j)-s.error[j]:exact(i,v);
             bool before=better(lo,v,hi,t);
             if(before){
                above++;
                if(mode==Nucleus)sum+=exp(min(64.,lo-hi));
                if(mode==Minp&&hi-lo<log(rel)-1e-12)ok=false;
             }
             if((before||mode==Full)&&better(lo+noise[j],v,hi+noise[k],t))ok=false;
          };
          if(!variant){for(int j:s.idx)if(ok)observe(j);}
          else{for(int j=0;j<n&&ok;j++)observe(j);}
          if(mode==Top&&above>=K)ok=false;
          // Lower bound on prefix probability above t, even if every
          // unobserved token below t has weight equal to that of t.
          if(mode==Nucleus&&sum*(1-mass)>mass*(V-above)*(1+1e-10))ok=false;
          result.yes[c]=ok;
       }
    }
    return result;
 }
 // Predict one path. At the first mismatch, restart at the newly revealed
 // child until the exact reference bonus is covered. This has no fixed round cap.
 pair<int,int> replay(const VI&chain,Method m,U seed,int guess){
    int total=0,rounds=0;
    for(unsigned position=0;position<chain.size();){
       int u=chain[position];bool agree=true;rounds++;
       while(u>=0){
          total++;auto&s=a[u];int next=-1;
          if(agree){
              assert(u==chain[position]);position++;
          }
          if(!s.children.empty()){
             if(!guess)next=s.children.front();
             else{
               // Optimistic comparator grants exact child dot products.
               VI ids=witness;
               if(guess==2&&m>=Top){
                   sort(ids.begin(),ids.end(),[&](int l,int r){
                        return better(exact(u,l),l,exact(u,r),r);
                   });
                   if(m==Top&&ids.size()>K)ids.resize(K);
                   if(m==Nucleus){
                      double sum=0,peak=exact(u,ids[0]),part=0;
                      for(int v:ids)sum+=exp(exact(u,v)-peak);
                      unsigned i=0;while(i<ids.size()&&part<mass*sum)part+=exp(exact(u,ids[i++])-peak);
                      ids.resize(i);
                   }
                   if(m==Minp)while(exact(u,ids.back())<exact(u,ids[0])+log(rel))ids.pop_back();
               }
               int v=-1;double high=-INFINITY;U key=mix(seed+s.depth);
               for(int id:ids){
                  double z=exact(u,id)+(m==Greedy?0:gumbel(key,id));
                  if(better(z,id,high,v)){v=id;high=z;}
               }
               for(int c:s.children)if(a[c].id==v)next=c;
             }
          }
          if(agree&&(position==chain.size()||chain[position]!=next))agree=false;
          u=next;
       }
    }
    assert(total>=int(chain.size())&&total<=N&&rounds<=int(chain.size()));
    return {total,rounds};
 }
 void trial(int tree,int rep,Method mode){
    U seed=mix((U(ctx)<<48)|(U(len)<<32)|(U(rep)<<9)|51);
    VI chain;int node=0;U digest=0;
    while(node>=0){
       chain.push_back(node);
       int t=winner(node,mode,seed);digest=mix(digest^t);
       int next=-1;for(int c:a[node].children)if(a[c].id==t)next=c;
       node=next;
    }
    array<Keep,4> r;
    for(int z=0;z<4;z++){
       r[z]=verify(mode,seed,z);
       for(int i:chain)assert(r[z].yes[i]);
    }
    for(int i=0;i<N;i++){
       assert(!r[2].yes[i]||r[1].yes[i]);
       assert(!r[1].yes[i]||r[0].yes[i]);
       assert(!r[2].yes[i]||r[3].yes[i]);
    }
    cout<<name<<','<<shape<<','<<tree<<','<<ctx<<','<<len<<','<<N<<','<<active<<','<<V<<','<<D<<','<<labels[mode]<<','<<rep<<','<<chain.size();
    for(auto&h:r)cout<<','<<h.count;
    cout<<','<<unique_tree<<','<<witness.size()<<','<<digest;
    if(extra)for(int z=0;z<3;z++){auto [n,r]=replay(chain,mode,seed,z);cout<<','<<n<<','<<r;}
    cout<<'\n';
 }
 void run(int reps,int limit){
    ifstream f("frontier/select/cache/"+name+"."+shape+".tree",ios::binary);
    B=take(f);N=take(f);D=take(f);V=take(f);
    assert(B==16&&(N==31||N==63)&&((D==576&&V==49152)||(D==896&&V==151936)));
    load();
    for(int b=0;b<min(B,limit);b++){
       read_tree(f);
       for(int m=0;m<Count;m++)for(int rep=0;rep<(m==0?1:reps);rep++)trial(b,rep,Method(m));
       cout.flush();cerr<<name<<' '<<shape<<' '<<b<<'\n';
    }
 }
};
int main(int argc,char**argv){
 assert(argc==5||argc==6);
 Panel p;p.extra=argc==6;p.name=argv[1];p.shape=argv[2];
 cout<<"model,shape,tree,context,prefix,nodes,parents,vocab,width,sampler,draw,reached,siblings,tree_union,context_union,guarded,tokens,rows,hash";
 if(p.extra)cout<<",first,first_passes,untruncated,untruncated_passes,restricted,restricted_passes";
 cout<<"\n";
 p.run(stoi(argv[3]),stoi(argv[4]));
}
