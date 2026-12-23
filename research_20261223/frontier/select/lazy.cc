#include "original.hh"
// Conditional chain replay. A witness may require another backbone pass.
// All final-head rows are compacted only when no protected sibling is missing.
struct Deferred {
 int rows=0,passes=0,tokens=0,projected=0,probes=0,drift=0;
 double body=0,head=0,total=0,prepare=0;
 vector<int> path;
 Deferred(Verify& tr,Bench& e,const Forest& f,int s,int B,int CH){
    auto t=Clock::now();int off=s*f.n,R=B*f.n;
    vector<int> frontier(B),position(R,-1),used;
    vector<bool> active(R,false);
    F stash(D*R);
    vector<vector<int>> ids(B);
    for(int v=0;v<B;v++){
       int z=v*f.n;
       position[z]=tr.nodes[tr.P+z].parent;
       frontier[v]=z;active[z]=true;
       for(int j=1;j<f.n;j++)ids[v].push_back(f.id[off+z+j]);
       auto& c=e.context[f.series[s+v]];ids[v].insert(ids[v].end(),c.begin(),c.begin()+f.len[s+v]);
    }
    tr.nodes.resize(tr.P);
    while(!frontier.empty()){
       int base=tr.nodes.size();
       vector<int> refs;
       for(int z:frontier){
           int p=f.p[z+off]<0?position[z]:position[f.p[z+off]-off];
           assert(p>=0);
           while(true){
              refs.push_back(z);p=tr.add(p,f.id[z+off],z/f.n,0,false);
              position[z]=p;
              if(f.children[z+off].empty())break;
              z=f.children[z+off][0]-off;
           }
       }
       int n=refs.size();assert(n);passes++;rows+=n;
       auto start=Clock::now();auto x=tr.norm(tr.encode(base),tr.final);
       for(auto& v:x)v=narrow(v);
       body+=elapsed(start);
       start=Clock::now();frontier.clear();
       for(int j=0;j<n;j++){
          int z=refs[j];if(!active[z])continue;
          used.push_back(z);
          auto u=x.data()+j*D;
          copy_n(u,D,stash.begin()+z*D);
          auto& children=f.children[z+off];if(children.empty())continue;
          double mu=(D+6)*ldexp(1.,-24),error=2.001*mu/(1-mu)*e.maxw*::norm(u)+1e-5;
          float best=-INFINITY;
          float score[128];int k=0;
          for(int id:ids[z/f.n]){
             float y=cblas_sdot(D,u,1,e.w.data()+id*D,1);
             score[k++]=y;best=max(best,y);probes++;
          }
          for(int global:children){
             int child=global-off;assert(child%f.n);
             if(score[child%f.n-1]<double(best)-2*error)continue;
             active[child]=true;
             if(position[child]<0)frontier.push_back(child);
          }
       }
       prepare+=elapsed(start);
    }
    assert(used.size()<=R&&rows<=R);
    projected=used.size();
    auto start=Clock::now();vector<Top> top(R);
    for(int j=0;j<projected;j++)copy_n(stash.data()+used[j]*D,D,e.compact.data()+j*D);
    for(int k=0;k<V;k+=CH){
       int m=min(CH,V-k);assert(m%4==0);
       cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,projected,m,D,1,e.compact.data(),D,e.w.data()+k*D,D,0,e.scratch.data(),m);
       for(int i=0;i<projected;i++){
          Top a=::reduce(e.scratch.data()+i*m,nullptr,m,k);
          top[used[i]].put(a.score,a.id);
       }
    }
    for(int v=0;v<B;v++){
       int z=v*f.n;
       while(z>=0){
          int id=top[z].id;assert(id>=0);path.push_back(id);tokens++;
          int next=-1;for(int child:f.children[z+off])if(f.id[child]==id){next=child-off;break;}
          z=next;
       }
       path.push_back(-1);
    }
    head=elapsed(start);total=elapsed(t);
    for(int z:used)for(int j=0;j<D;j++)drift+=stash[z*D+j]!=f.h[(off+z)*D+j];
 }
};
int main(int argc,char**argv){
 int reps=argc>1?atoi(argv[1]):2;
 Bench e;Verify tr(e.w);
 cout<<"dim,kind,batch,request,rep,mode,bodyrows,headrows,tokens,passes,head,body,total,drift,mismatch,probe,prep,firsttokens,firsttime\n";
 for(string kind:{"latebeam","latebinary"}){
   Forest f(kind,e.maxw);permute(f);
   int CH=1024;
   for(int B:{4,1}){
     e.scratch.resize(B*f.n*CH);e.compact.resize(B*f.n*D);
     for(int s=0;s<f.trees;s+=B){
       tr.prefill(e,f,s,B);
       auto ref=e.run(f,s,B,CH,0,0);
       for(int rep=0;rep<reps;rep++)for(int a=0;a<2;a++){
         int mode=8+(a+rep+s/B)%2;tr.prefill(e,f,s,B);
         cout<<D<<','<<kind<<','<<B<<','<<s<<','<<rep<<','<<mode<<',';
         if(mode==8){
            Replay x(tr,e,f,s,B,CH);
            cout<<x.rows<<','<<x.rows<<','<<x.tokens<<','<<x.passes<<','<<x.head<<','<<x.body<<','<<x.total<<','<<x.drift<<','<<(x.path!=ref.path)<<",0,0,"<<x.first<<','<<x.firstTime<<endl;
         }else{
            Deferred x(tr,e,f,s,B,CH);
            cout<<x.rows<<','<<x.projected<<','<<x.tokens<<','<<x.passes<<','<<x.head<<','<<x.body<<','<<x.total<<','<<x.drift<<','<<(x.path!=ref.path)<<','<<x.probes<<','<<x.prepare<<",0,0"<<endl;
         }
       }
     }
   }
 }
}
