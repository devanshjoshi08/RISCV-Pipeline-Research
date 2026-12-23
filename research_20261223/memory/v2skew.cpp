// Bank word = (addr >> 3 & 7) xor rotation[addr >> 6 & 63].
// Train on additive co-issue edge costs, then score exact grants on frozen bundles.
#include "qsample.h"
#include <random>
using Rotation=array<u8,64>;
int maskxor[256][8]{};
struct Bundle {
  u8 set[3]{}, mask[3]{}, n=0, active=0;
  bool collide(int a,int b,const Rotation& m)const {
    return set[a]!=set[b] && (mask[a]&maskxor[mask[b]][m[set[a]]^m[set[b]]]);
  }
  int cost(const Rotation& m)const {
    bool first=collide(0,1,m);
    int loss=(active&2)&&first;
    if(n==3 && (active&4))loss+=collide(0,2,m)||(!first&&collide(1,2,m));
    return loss;
  }
};
struct Graph {
  int loads=0;
  double w[64][64][8]{};
  void add(const Bundle& b){
    for(int x=1;x<b.n;x++)if((b.active>>x)&1)for(int y=0;y<x;y++){
       int a=b.set[x],c=b.set[y];
       if(a==c)continue;
       for(int d=0;d<8;d++)if(b.mask[x]&maskxor[b.mask[y]][d]){
           w[a][c][d]++;w[c][a][d]++;
       }
    }
  }
  void include(const Graph& g){
    require(g.loads>0,"no loads");
    for(int i=0;i<64;i++)for(int j=0;j<64;j++)for(int d=0;d<8;d++)w[i][j][d]+=g.w[i][j][d]/g.loads;
  }
  double cost(const Rotation& m)const{
    double z=0;
    for(int i=0;i<64;i++)for(int j=0;j<i;j++)z+=w[i][j][m[i]^m[j]];
    return z;
  }
  // All 8^6 maps linear in set bits, built by combining selected columns.
  Rotation affine()const{
    double compressed[64][8]{};
    for(int i=0;i<64;i++)for(int j=0;j<i;j++)for(int d=0;d<8;d++)compressed[i^j][d]+=w[i][j][d];
    double best=1e300;
    Rotation cur{},win{};
    for(int code=0;code<(1<<18);code++){
       double z=0;
       for(int i=1;i<64;i++){
          cur[i]=cur[i&(i-1)]^((code>>(3*__builtin_ctz(i)))&7);
          z+=compressed[i][cur[i]];
       }
       if(z<best){best=z;win=cur;}
    }
    require(abs(best-cost(win))<1e-6,"affine mismatch");return win;
  }
  Rotation graph(Rotation start)const{
    double best=cost(start);Rotation win=start;
    mt19937 rand(2143);
    for(int trial=0;trial<16;trial++){
       Rotation m=start;
       if(trial==1)m={};
       if(trial>1)for(auto&v:m)v=rand()&7;
       for(int iter=0;iter<32;iter++){
          bool changed=false;int origin=rand()&63,step=(rand()&63)|1;
          for(int k=0;k<64;k++){
             int i=(origin+k*step)&63;
             double v[8]{};
             for(int j=0;j<64;j++)for(int d=0;d<8;d++)v[d^m[j]]+=w[i][j][d];
             int low=min_element(v,v+8)-v;
             if(v[low]<v[m[i]]){m[i]=low;changed=true;}
          }
          if(!changed)break;
       }
       double z=cost(m);if(z<best){best=z;win=m;}
    }
    return win;
  }
};
struct Data {
   Graph warm,measure;
   string name,stage;
   vector<Bundle> bs;
   int end;
   bool training=false;
   void ingest(int skip,int cfg,string arg){
      size_t sep=arg.find('='),phase=arg.find(':');
      require(phase<sep,"stage:name=path");
      stage=arg.substr(0,phase);name=arg.substr(phase+1,sep-phase-1);
      training=stage=="first"||stage=="v2";
      end=stage=="v2"?2000000:stage=="phase2"?1800000:2400000;
      QSample q(cfg);q.ingest(arg.substr(sep+1),end);
      Bundle b{};int t=-1;
      auto flush=[&](){
        if(b.n>=2){
          if(b.active){bs.push_back(b);measure.add(b);}
          b.active^=(1<<b.n)-1;
          if(b.active)warm.add(b);
        }
        b={};
      };
      for(auto& o:q.ops)if(!o.write){
         (o.n>skip?measure:warm).loads++;
         if(o.width>16 || o.ea/64!=(o.ea+o.width-1)/64)continue;
         if(t!=o.addr){flush();t=o.addr;}
         require(b.n<3,"load cap");
         b.set[b.n]=o.ea/64%64;
         int first=o.ea/8%8,last=(o.ea+o.width-1)/8%8;
         b.mask[b.n]=((1<<(last-first+1))-1)<<first;
         if(o.n>skip)b.active|=1<<b.n;
         b.n++;
      }
      flush();
   }
   void test(string tag,const Rotation& m,int cfg)const{
      long sum=0;
      for(auto& b:bs)sum+=b.cost(m);
      cout<<stage<<","<<name<<","<<cfg<<","<<training<<","<<measure.loads<<","<<tag<<","<<sum<<","<<(long)measure.cost(m)<<",";
      for(int x:m)cout<<x;
      cout<<endl;
   }
};
int main(int argc,char**argv)try{
  require(argc>3,"v2skew SKIP CFG stage:name=file ...");
  int skip=stoi(argv[1]),cfg=stoi(argv[2]);
  for(int i=0;i<256;i++)for(int d=0;d<8;d++)for(int j=0;j<8;j++)if((i>>j)&1)maskxor[i][d]|=1<<(j^d);
  vector<Data> records(argc-3);
  Graph all,cbp,spec;
  for(int i=3;i<argc;i++){
    auto& r=records[i-3];r.ingest(skip,cfg,argv[i]);if(r.training){all.include(r.measure);(r.stage=="first"?cbp:spec).include(r.measure);}
  }
  Rotation mod{},low{},fold{};
  for(int x=0;x<64;x++){low[x]=x&7;fold[x]=(x^(x>>3))&7;}
  auto af=all.affine(),cg=all.graph(af);
  auto ca=cbp.affine(),cs=cbp.graph(ca),sa=spec.affine(),ss=spec.graph(sa);
  cout<<"stage,trace,cfg,training,loads,model,lost,edges,rotation"<<endl;
  for(auto& r:records){
    auto wa=r.warm.affine(),wg=r.warm.graph(wa),ma=r.measure.affine(),mg=r.measure.graph(ma);
    r.test("mod",mod,cfg);r.test("low",low,cfg);r.test("fold",fold,cfg);
    r.test("fixed_linear",af,cfg);r.test("fixed_skew",cg,cfg);
    bool arm=r.stage=="first"||r.stage=="fresh";
    r.test("disjoint_linear",arm?sa:ca,cfg);r.test("disjoint_skew",arm?ss:cs,cfg);
    r.test("warm_linear",wa,cfg);r.test("warm_skew",wg,cfg);
    r.test("future_linear",ma,cfg);r.test("future_skew",mg,cfg);
  }
  return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
