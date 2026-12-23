#define main plain_main
#include "screen.cc"
#undef main
#include <chrono>
#include <arm_neon.h>
using Clock=chrono::steady_clock;
static double elapsed(Clock::time_point a){return chrono::duration<double,micro>(Clock::now()-a).count();}
static int get(ifstream& f){int32_t x;assert(f.read((char*)&x,4));return x;}
static double norm(const float* p){double s=0;for(int k=0;k<D;k++)s+=double(p[k])*p[k];return sqrt(s);}
struct Top{
 float score=-INFINITY;int id=-1;
 void put(float a,int r){if(a>score||(a==score&&r<id)){score=a;id=r;}}
};
static inline Top reduce(const float* y,const float* noise,int m,int base){
   float32x4_t a=vdupq_n_f32(-INFINITY),b=a,c=a,d=a;
   int k=0;
   for(;k+16<=m;k+=16){
     float32x4_t u=vld1q_f32(y+k),v=vld1q_f32(y+k+4),w=vld1q_f32(y+k+8),z=vld1q_f32(y+k+12);
     if(noise){u=vaddq_f32(u,vld1q_f32(noise+k));v=vaddq_f32(v,vld1q_f32(noise+k+4));
               w=vaddq_f32(w,vld1q_f32(noise+k+8));z=vaddq_f32(z,vld1q_f32(noise+k+12));}
     a=vmaxq_f32(a,u);b=vmaxq_f32(b,v);c=vmaxq_f32(c,w);d=vmaxq_f32(d,z);
   }
   float mx=vmaxvq_f32(vmaxq_f32(vmaxq_f32(a,b),vmaxq_f32(c,d)));
   for(;k<m;k++)mx=max(mx,y[k]+(noise?noise[k]:0.f));
   for(int j=0;j<m;j+=4) {
     auto q=vld1q_f32(y+j);if(noise)q=vaddq_f32(q,vld1q_f32(noise+j));
     auto hit=vceqq_f32(q,vdupq_n_f32(mx));
     if(vmaxvq_u32(hit))for(int t=0;t<4;t++)if((y[j+t]+(noise?noise[j+t]:0.f))==mx)return {mx,base+j+t};
   }
   abort();
}
static inline bool ambiguous(const float* y,const float* g,int m,int omit,double cut){
   for(int k=0;k<m;k++)if(k!=omit&&y[k]+(g?g[k]:0.f)>=cut)return true;
   return false;
}
struct Forest {
 int trees,n;
 F h,nBound;
 vector<int> p,id,depth,series,len;
 vector<vector<int>> children;
 Forest(string name,double maxw){
    ifstream f("cache/"+string(D==576?"smol":"qwen")+"."+name+".tree",ios::binary);assert(f);
    trees=get(f);n=get(f);assert(get(f)==D&&get(f)==V);
    h.resize(trees*n*D);nBound.resize(trees*n);children.resize(trees*n);
    for(int s=0;s<trees;s++){
       series.push_back(get(f));len.push_back(get(f));
       for(int i=0;i<n;i++){
          int z=s*n+i,parent=get(f);assert(parent<i);
          p.push_back(parent<0?-1:parent+s*n);id.push_back(get(f));
          if(i)children[p[z]].push_back(z);
          depth.push_back(i?depth[p[z]]+1:0);assert(depth[z]<8);
          auto x=h.data()+z*D;assert(f.read((char*)x,4*D));
          double mu=(D+6)*ldexp(1.,-24);
          nBound[z]=float(2.001*mu/(1-mu)*maxw*norm(x)+1e-5);
       }
    }
 }
};
struct Run {
 int passes=0,nodes=0,visited=0,rescans=0,suspect=0,probes=0;
 double prepare=0,mat=0,reduce=0,replay=0,total=0;
 vector<int> path,pred;
};
struct Bench{
 Model m; F w=m.read("model.embed_tokens",V*D),g,scratch,compact;
 double maxw=0;
 Bench(){
   for(int i=0;i<V;i++)maxw=max(maxw,norm(w.data()+i*D));
   g.resize(16*8*V);
   for(int j=0;j<16*8;j++)for(int k=0;k<V;k++)g[j*V+k]=noise(j,k);
 }
 Run run(const Forest& f,int b0,int B,int CH,bool sample,int mode){
    Run r;
    auto t=Clock::now();
    int full=f.n*B,off=b0*f.n,tiles=(V+CH-1)/CH;
    auto noisePtr=[&](int z)->const float*{return sample?g.data()+((z/f.n)*8+f.depth[z])*V:nullptr;};
    vector<bool> active(full,!mode);

    auto follow=[&](int z){
        do{
          active[z-off]=true;
          if(f.children[z].empty())break;
          z=f.children[z][0];
        }while(true);
    };
    if(mode==3)for(int v=b0;v<b0+B;v++)follow(v*f.n);
    if(mode==1||mode==2||mode==4) {
       int extra=mode==4?128:0;
       for(int v=b0;v<b0+B;v++){
          active[v*f.n-off]=true;
          vector<float> scores(f.n);
          F pool;
          int cols=f.n-1+extra;
          if(mode!=1){
             F gather(cols*D);
             for(int j=0;j<cols;j++){
                 int id=j<f.n-1?f.id[v*f.n+j+1]:j-(f.n-1);
                 copy_n(w.data()+id*D,D,gather.data()+j*D);
             }
             pool.resize(cols*f.n);
             cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,f.n,cols,D,1,f.h.data()+v*f.n*D,D,gather.data(),D,0,pool.data(),cols);
             r.probes+=cols*f.n;
          }
          for(int j=0;j<f.n;j++){
             int z=v*f.n+j;
             if(f.children[z].empty())continue;
             float best=-INFINITY;
             const float* g0=noisePtr(z);
             if(mode==1){
                 for(int k:f.children[z]){
                    int id=f.id[k];
                    float score=cblas_sdot(D,f.h.data()+z*D,1,w.data()+id*D,1)+(g0?g0[id]:0.f);
                    r.probes++;
                    scores[k-v*f.n]=score;best=max(best,score);
                 }
             }else{
                 for(int k=0;k<cols;k++){
                     int id=k<f.n-1?f.id[v*f.n+k+1]:k-(f.n-1);
                     float score=pool[j*cols+k]+(g0?g0[id]:0.f);
                     if(k<f.n-1)scores[k+1]=score;
                     best=max(best,score);
                 }
             }
             if(active[z-off])for(int k:f.children[z])if(scores[k-v*f.n]>=double(best)-2.*f.nBound[z])active[k-off]=true;
          }
       }
    }
    vector<Top> all(full);
    bool again=true;
    while(again){
      again=false;r.passes++;
      vector<int> map;map.reserve(full);
    for(int z=off;z<off+full;z++)if(active[z-off]&&all[z-off].id<0){
        if(mode)copy_n(f.h.data()+z*D,D,compact.data()+map.size()*D);
        map.push_back(z);
    }
    int rows=map.size();r.nodes+=rows;assert(rows);
    vector<float> maxChunk(mode?rows*tiles:0,-INFINITY);
    vector<bool> near(rows,false);
    if(r.passes==1)r.prepare=elapsed(t);
    for(int k=0;k<tiles;k++){
       int b=k*CH,m=min(CH,V-b);assert(m%4==0);
       auto start=Clock::now();
       cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,rows,m,D,1,mode?compact.data():f.h.data()+off*D,D,w.data()+b*D,D,0,scratch.data(),m);
       r.mat+=elapsed(start);start=Clock::now();
       for(int i=0;i<rows;i++){
          int z=map[i];const float* ng=noisePtr(z);if(ng)ng+=b;
          const float* y=scratch.data()+i*m;
          Top a=::reduce(y,ng,m,b);Top& old=all[z-off];
          if(mode){
             maxChunk[i*tiles+k]=a.score;
             if(a.score>old.score)near[i]=ambiguous(y,ng,m,a.id-b,double(a.score)-2.*f.nBound[z]);
          }
          old.put(a.score,a.id);
       }
       r.reduce+=elapsed(start);
    }
    if(mode) {
       auto start=Clock::now();
       vector<vector<int>> re(tiles);
       for(int i=0;i<rows;i++){
          int z=map[i];Top& top=all[z-off];
          vector<int> relevant;
          for(int k=0;k<tiles;k++)if(maxChunk[i*tiles+k]>=double(top.score)-2.*f.nBound[z])relevant.push_back(k);
          if(near[i]||relevant.size()>1){
             r.suspect++;for(int k:relevant)re[k].push_back(z);
             top=Top{};
          }
       }
       for(int k=0;k<tiles;k++)if(re[k].size()){
          int b=k*CH,m=min(CH,V-b);
          r.rescans++;
          cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,full,m,D,1,f.h.data()+off*D,D,w.data()+b*D,D,0,scratch.data(),m);
          for(int z:re[k]){
             const float* ng=noisePtr(z);if(ng)ng+=b;
             Top a=::reduce(scratch.data()+(z-off)*m,ng,m,b);
             all[z-off].put(a.score,a.id);
          }
       }
       r.replay+=elapsed(start);
    }

      if(mode==3){
         for(int v=b0;v<b0+B;v++){
            int z=f.n*v;
            while(true){
               int id=all[z-off].id;
               if(id<0){follow(z);again=true;break;}
               int next=-1;
               for(int k:f.children[z])if(f.id[k]==id){next=k;break;}
               if(next<0)break;
               z=next;
            }
         }
      }
    }
    r.pred.resize(full,-1);for(int i=0;i<full;i++)r.pred[i]=all[i].id;
    for(int v=b0;v<b0+B;v++){
      int z=v*f.n;
      while(true){
         assert(active[z-off]);int token=all[z-off].id;assert(token>=0);
         r.path.push_back(token);r.visited++;
         int next=-1;
         for(int child:f.children[z])if(f.id[child]==token){next=child;break;}
         if(next<0)break;z=next;
      }
      r.path.push_back(-1);
    }
    r.total=elapsed(t);return r;
 }
};
int main(int argc,char**argv){
 int reps=argc>1?atoi(argv[1]):1;
 Bench e;
 cout<<"dim,kind,batch,chunk,request,T,rep,mode,active,needed,probes,suspect,replayed,prep,gemm,reduce,replay,passes,total\n";
 for(string kind:{"latebeam","latebinary","beam","binary"}){
   Forest f(kind,e.maxw);assert(f.trees==16);
   for(int B:{1,4})for(int CH:{1024}){
     e.scratch.resize(B*f.n*CH);e.compact.resize(B*f.n*D);
     for(int s=0;s<f.trees;s+=B)for(int T:{0,1})for(int rep=0;rep<reps;rep++){
        Run r[5];
        for(int a=0;a<5;a++){
           int mode=(a+s/B+T+rep)%5;
           Run v=e.run(f,s,B,CH,T,mode);
           cout<<D<<','<<kind<<','<<B<<','<<CH<<','<<s<<','<<T<<','<<rep<<','<<mode<<','<<v.nodes<<','<<v.visited<<','<<v.probes<<','<<v.suspect<<','<<v.rescans<<','<<v.prepare<<','<<v.mat<<','<<v.reduce<<','<<v.replay<<','<<v.passes<<','<<v.total<<'\n';
           r[mode]=std::move(v);
        }
        for(int a=1;a<5;a++){
           assert(r[0].path==r[a].path);
           for(int i=0;i<r[0].pred.size();i++)if(r[a].pred[i]>=0)assert(r[a].pred[i]==r[0].pred[i]);
        }
     }
   }
 }
}
