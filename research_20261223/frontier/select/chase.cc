#include "speed.hh"
// Aggressive alternative. Send only the best ranked draft chain through all
// layers. On a match to another child, run a new batch of outstanding suffixes.
// Compact backbone math is not guaranteed identical. Record and test drift.
struct Replay {
 int rows=0,passes=0,tokens=0,first=0,firstRows=0,drift=0;
 double body=0,head=0,total=0,firstTime=0;
 vector<int> path,winners;
 Replay(Verify& tr,Bench& e,const Forest& f,int s,int B,int CH){
    auto t=Clock::now();
    int off=s*f.n;
    vector<int> frontier(B),position(B*f.n,-1);
    winners.resize(f.n*B,-1);
    for(int v=0;v<B;v++){
       int z=(s+v)*f.n;
       position[z-off]=tr.nodes[tr.P+v*f.n].parent;
       frontier[v]=z;
    }
    tr.nodes.resize(tr.P);
    while(true){
       int base=tr.nodes.size();
       vector<int> refs;
       for(int z:frontier)if(z>=0){
           int p=f.p[z]<0?position[z-off]:position[f.p[z]-off];
           assert(p>=0);
           while(true){
              refs.push_back(z);p=tr.add(p,f.id[z],z/f.n,0,false);
              position[z-off]=p;
              if(f.children[z].empty())break;
              z=f.children[z][0];
           }
       }
       int n=refs.size();if(!n)break;passes++;rows+=n;
       auto start=Clock::now();auto x=tr.norm(tr.encode(base),tr.final);
       for(auto& v:x)v=narrow(v);
       body+=elapsed(start);
       start=Clock::now();
       vector<Top> top(n);
       for(int q=0;q<V;q+=CH){
          int m=min(CH,V-q);assert(m%4==0);
          cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,n,m,D,1,x.data(),D,e.w.data()+q*D,D,0,e.scratch.data(),m);
          for(int i=0;i<n;i++){
             Top a=::reduce(e.scratch.data()+i*m,nullptr,m,q);
             top[i].put(a.score,a.id);
          }
       }
       for(int i=0;i<n;i++)winners[refs[i]-off]=top[i].id;
       for(int& z:frontier)while(z>=0){
          int id=winners[z-off];if(id<0)break;
          tokens++;int child=-1;
          for(int v:f.children[z])if(f.id[v]==id){child=v;break;}
          z=child;
       }
       head+=elapsed(start);
       // Keep validation outside estimated elapsed time.
       total=elapsed(t);
       if(passes==1){first=tokens;firstRows=rows;firstTime=total;}
       auto check=Clock::now();
       for(int j=0;j<n;j++)for(int k=0;k<D;k++)drift+=x[j*D+k]!=f.h[refs[j]*D+k];
       t+=Clock::now()-check;
    }
    for(int v=0;v<B;v++){
       int z=(s+v)*f.n;
       while(z>=0){
          int id=winners[z-off];assert(id>=0);path.push_back(id);
          int next=-1;for(int v:f.children[z])if(f.id[v]==id){next=v;break;}
          z=next;
       }
       path.push_back(-1);
    }
 }
};
int main(int argc,char**argv){
 int reps=argc>1?atoi(argv[1]):1;
 Bench e;Verify tr(e.w);
 cout<<"dim,kind,batch,chunk,request,rep,mode,active,needed,probes,passes,head,body,total,drift,mismatch,firsttokens,firstrows,firsttime\n";
 for(string kind:{"latebeam","latebinary"}){
   Forest f(kind,e.maxw);assert(f.trees==16);permute(f);
   const F archive=f.h;
   for(int B:{4,1})for(int CH:{1024}){
     e.scratch.resize(B*f.n*CH);e.compact.resize(B*f.n*D);
     for(int s=0;s<f.trees;s+=B)for(int rep=0;rep<reps;rep++){
       vector<int> order={0,5,8};rotate(order.begin(),order.begin()+(s/B+rep)%3,order.end());
       Run r[2];vector<int> answer;int cx=0;
       for(int mode:order){
          tr.prefill(e,f,s,B);
          int drift=0,first=0,firstRows=0;double firstTime=0;
          Run v;
          double body=0,all=0;
          if(mode==8){
             Replay q(tr,e,f,s,B,CH);
             body=q.body;all=q.total;first=q.first;firstRows=q.firstRows;firstTime=q.firstTime;
             v.nodes=q.rows;v.visited=q.tokens;v.total=q.head;v.passes=q.passes;v.path=std::move(q.path);drift=q.drift;
          } else {
             auto t=Clock::now();
             body=tr.compute(e,f,s,B,mode);v=e.run(f,s,B,CH,false,mode);all=elapsed(t);
             for(int j=s*f.n*D;j<(s+B)*f.n*D;j++)drift+=f.h[j]!=archive[j];
          }
          int different=0;
          if(cx++)different=answer!=v.path;else answer=v.path;
          cout<<D<<','<<kind<<','<<B<<','<<CH<<','<<s<<','<<rep<<','<<mode<<','<<v.nodes<<','<<v.visited<<','<<v.probes<<','<<v.passes<<','<<v.total<<','<<body<<','<<all<<','<<drift<<','<<different<<','<<first<<','<<firstRows<<','<<firstTime<<endl;
          if(mode!=8)r[mode==5]=std::move(v);
       }
       assert(r[0].path==r[1].path);
       for(int i=0;i<r[0].pred.size();i++)if(r[1].pred[i]>=0)assert(r[1].pred[i]==r[0].pred[i]);
     }
   }
 }
}
