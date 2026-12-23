#include "speed.hh"
int main(int argc,char**argv){
 Bench e;
 cout<<"dim,kind,batch,chunk,request,T,rep,mode,active,needed,probes,suspect,replayed,prep,gemm,reduce,replay,passes,total\n";
 int limit=argc>1?atoi(argv[1]):16;
 for(string kind:{"latebeam","latebinary"}){
   Forest f(kind,e.maxw);assert(f.trees==16);permute(f);
   for(int B:{4,1}){
     vector<int> choices={256,1024,4096,16384,V},modes={0,3,5,6,7};
     e.scratch.resize(B*f.n*V);e.compact.resize(B*f.n*D);
     for(int s=0;s<limit;s+=B)for(int T:{0,1}){
       vector<pair<int,int>> order;
       for(int CH:choices)for(int mode:modes){
          if((mode==6||mode==7)&&CH!=1024)continue;
          if(T&&CH!=1024)continue;
          order.emplace_back(CH,mode);
       }
       mt19937 rng(s+T*99+B*113+f.n*131);
       shuffle(order.begin(),order.end(),rng);
       map<int,map<int,Run>> all;
       for(auto [CH,mode]:order){
           Run v=e.run(f,s,B,CH,T,mode);
           cout<<D<<','<<kind<<','<<B<<','<<CH<<','<<s<<','<<T<<','<<0<<','<<mode<<','<<v.nodes<<','<<v.visited<<','<<v.probes<<','<<v.suspect<<','<<v.rescans<<','<<v.prepare<<','<<v.mat<<','<<v.reduce<<','<<v.replay<<','<<v.passes<<','<<v.total<<'\n';
           all[CH][mode]=std::move(v);
       }
       for(auto& [k,r]:all)for(auto& [a,u]:r){
           assert(r.at(0).path==u.path);
           for(int i=0;i<r.at(0).pred.size();i++)if(u.pred[i]>=0)assert(u.pred[i]==r.at(0).pred[i]);
       }
       cout.flush();
     }
   }
 }
}
