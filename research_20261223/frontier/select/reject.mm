#include "rejectcore.hh"
#include "../../audit/reject_rng.hh"
#include <sstream>
using Vec=vector<double>;
struct Proposal {
 Vec q,Q;
 vector<int> ids;
};
struct RunResult {
 Stats st;int first=0,nonfirst=0;
 double sample=0,probe=0;
};
struct InputDraw {
 string key;
 int w,n,parents;
 vector<F> states;
 vector<vector<uint64_t>> hashes;
 vector<vector<vector<int>>> paths;
 explicit InputDraw(int width,int n):w(width),n(n),parents((n-1)/w){
    key=string("../../audit/reject_")+(D==576?"smol":"qwen")+"_late_"+to_string(w);
    ifstream f(key+".draft",ios::binary);assert(f);
    for(int s=0;s<16;s++){
       hashes.emplace_back(n);states.emplace_back(n*D);
       for(int j=0;j<n;j++){
          assert(f.read((char*)&hashes[s][j],8));assert(f.read((char*)&states[s][j*D],4*D));
          assert((j<parents)==bool(hashes[s][j]));
       }
    }
    paths.resize(16,vector<vector<int>>(16));
    ifstream g(key+"_paths.csv");assert(g);string row;getline(g,row);
    while(getline(g,row)){
       replace(row.begin(),row.end(),',',' ');istringstream in(row);
       int s,draw,k,node,tok,last;assert(in>>s>>draw>>k>>node>>tok>>last);
       assert(paths[s][draw].size()==k);paths[s][draw].push_back(tok);
    }
 }
};
struct Reject {
 InputDraw& a;
 Trial& c;
 TensorHead& p;Metal& g;
 int w,P;
 vector<int> sid;
 vector<Proposal> draft;
 vector<vector<int>> unique;
 Reject(Trial& c,Bench& e,InputDraw& a):a(a),c(c),p(c.p),g(c.g),w(a.w),P(a.parents){
   draft.resize(c.R);unique.resize(c.B);
   F tmp(P*V);
   for(int t=0;t<c.B;t++){
      int v=c.off/c.N+t,s=c.f.series[v]*2+(c.f.len[v]==24);sid.push_back(s);
      cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,P,V,D,1,a.states[s].data(),D,e.w.data(),D,0,tmp.data(),V);
      for(int j=0;j<P;j++){
         int z=t*c.N+j;
         auto& q=draft[z];auto x=tmp.data()+j*V;
         assert(rejection::digest(x,V)==a.hashes[s][j]);
         q.q=rejection::weights(x,V);q.ids=rejection::sample(x,V,s,j,w);
         Vec sub=q.q;
         for(int k=0;k<w;k++){
            int child=c.f.children[z+c.off][k];assert(c.f.id[child]==q.ids[k]);
            q.Q.push_back(rejection::sum(sub));sub[q.ids[k]]=0;
         }
      }
      auto ids=(int*)p.ids.contents;
      vector<int> seen;
      for(int u=0;u<c.C;u++){
         int id=ids[t*c.C+u];
         if(find(seen.begin(),seen.end(),id)==seen.end()){
            seen.push_back(id);unique[t].push_back(u);
         }
      }
   }
 }
 double u(int z,int k,int draw)const{return rejection::uniform(2,sid[z/c.N],z%c.N,k,draw);}
 void prior(int draw,vector<char>& active,Stats& st){
    auto cm=g.command();Meta m=c.m;m.Vm=roundTo(c.B*c.C,p.nr);m.R=roundTo(c.R,p.mr);
    p.gather(cm,p.W,p.ids,p.prepared,c.m,c.B*c.C);
    p.multiply(cm,p.X,p.prepared,p.subset,m);
    g.wait(cm,st);
    // Only initial Q and q at offered tokens are consulted. Summing the observed target
    // masses here needs no unknown q values from the other parents.
    auto sub=(float*)p.subset.contents;
    for(int t=0;t<c.B;t++){
       int base=t*c.N;active[base]=true;
       for(int j=0;j<P;j++){
          int z=base+j;if(!active[z])continue;
          auto& q=draft[z];auto x=sub+z*m.Vm+t*c.C;
          double mx=-INFINITY;for(int k:unique[t])mx=max(mx,double(x[k]));
          double mass=0;for(int k:unique[t])mass+=exp(x[k]-mx);
          double floor=mass/q.Q[0],lo=floor*u(z,0,draw);
          for(int k=0;k<w;k++){
             int ch=c.f.children[c.off+z][k]-c.off;
             double ratio=exp(x[ch-base-1]-mx)/q.q[q.ids[k]];
             if(ratio>=lo*(1.-1e-9))active[ch]=true;
             lo=max(floor,max(lo,ratio/(k?1.:u(z,0,draw))));
          }
       }
    }
 }
 pair<int,int> decide(int z,const float* y,int draw,RunResult& r){
    Vec prev=rejection::weights(y,V);
    auto& q=draft[z];int owner=sid[z/c.N],j=z%c.N;
    if(j<P){
       auto child=c.f.children[z+c.off];
       for(int k=0;k<w;k++){
          double mass=rejection::sum(prev);int idx=q.ids[k];
          assert(mass>0);
          if(u(z,k,draw)*(q.q[idx]/q.Q[k])<prev[idx]/mass){
             if(k)r.nonfirst++;
             return {idx,child[k]-c.off};
          }
          for(int h=0;h<V;h++)prev[h]=max(0.,prev[h]/mass-q.q[h]/q.Q[k]);
          for(int j2=0;j2<=k;j2++)assert(!prev[q.ids[j2]]);
       }
    }
    return {rejection::choose(prev,rejection::uniform(3,owner,j,0,draw)),-1};
 }
 vector<int> expected(int draw)const{
    vector<int> r;
    for(auto s:sid){auto& a0=a.paths[s][draw];r.insert(r.end(),a0.begin(),a0.end());r.push_back(-1);}
    return r;
 }
 RunResult run(int mode,int draw){
    auto start=Clock::now();RunResult result;Stats& r=result.st;
    vector<char> active(c.R,mode<2);
    if(mode>=2){auto begin=Clock::now();prior(draw,active,r);result.probe=elapsed(begin);}
    vector<int> roots(c.B);for(int t=0;t<c.B;t++)roots[t]=t*c.N;
    vector<vector<int>> paths(c.B);
    bool next=true;
    while(next){
       next=false;
       int* sel=(int*)p.selected.contents;int n=0;vector<int> slot(c.R,-1);
       auto add=[&](int z){sel[n]=z;slot[z]=n++;};
       if(mode==0||mode==2){
          for(int z=0;z<c.R;z++)if(active[z])add(z);
       }else{
          for(int z:roots)while(z>=0){
             add(z);int u=-1;
             for(int h:c.f.children[z+c.off])if(active[h-c.off]){u=h-c.off;break;}
             z=u;
          }
       }
       assert(n>0);if(!result.first)result.first=n;
       auto cm=g.command();
       if(mode)p.gather(cm,p.X,p.selected,p.compact,c.m,n);
       auto m=c.m;m.R=roundTo(n,p.mr);p.multiply(cm,mode?p.compact:p.X,p.W,p.Y,m);
       g.wait(cm,r);r.rows+=m.R;r.active+=n;
       auto eval=Clock::now();auto y=(float*)p.Y.contents;
       for(int t=0;t<c.B;t++)while(roots[t]>=0){
          int z=roots[t];assert(active[z]);
          int k=slot[z];
          if(k<0){assert(mode==1||mode==3);next=true;break;}
          auto [tok,ch]=decide(z,y+k*V,draw,result);
          paths[t].push_back(tok);r.visited++;roots[t]=ch;
       }
       result.sample+=elapsed(eval);
    }
    for(auto& v:paths){r.path.insert(r.path.end(),v.begin(),v.end());r.path.push_back(-1);}
    r.wall=elapsed(start);return result;
 }
};
int main(int argc,char**argv){
 @autoreleasepool {
   int draws=argc>1?atoi(argv[1]):4;
   int limit=argc>2?atoi(argv[2]):16;
   int mr=argc>3?atoi(argv[3]):32;
   Metal g;Bench e;TensorHead p(g,e);p.set(mr);
   cout<<"dim,width,batch,request,draw,mode,tile,rows,active,needed,launches,first,nonfirst,wall,gpu,sample,probe,mismatch,vsCPU\n";
   for(int w:{2,4}){
      Forest f("reject"+to_string(w),e.maxw);permute(f);InputDraw a(w,f.n);
      for(int B:{1,4})for(int s=0;s<limit;s+=B)@autoreleasepool{
         Trial c(e,p,f,s,B);Reject r(c,e,a);
         if(!s)for(int v=0;v<4;v++)r.run(v,15);
         for(int draw=0;draw<draws;draw++){
           auto expected=r.expected(draw);vector<int> base;
           for(int arm=0;arm<4;arm++)@autoreleasepool{
             int mode=(arm+draw+s/B)%4;
             auto result=r.run(mode,draw);auto& q=result.st;
             if(!arm)base=q.path;
             cout<<D<<','<<w<<','<<B<<','<<s<<','<<draw<<','<<mode<<','<<mr<<','<<q.rows<<','<<q.active<<','<<q.visited<<','<<q.launches<<','<<result.first<<','<<result.nonfirst<<','<<q.wall<<','<<q.gpu<<','<<result.sample<<','<<result.probe<<','<<(q.path!=base)<<','<<(q.path!=expected)<<endl;
             assert(q.path==base);
           }
         }
      }
   }
 }
 return 0;
}
