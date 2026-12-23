#include "model.hh"
Forest choose(string kind,const Forest& f,int w){
   Forest g=f;g.n=w;
   g.h.resize(w*f.trees*D);g.nBound.resize(w*f.trees);g.p.resize(w*f.trees);g.depth.resize(w*f.trees);
   g.id.resize(w*f.trees);g.children.assign(w*f.trees,{});
   ifstream file("cache/"+string(D==576?"smol":"qwen")+"."+kind+".tree.score",ios::binary);assert(file);
   for(int i=0;i<f.trees;i++){
      vector<double> rank(f.n);assert(file.read((char*)rank.data(),f.n*8));
      vector<int> order(f.n),newrow(f.n,-1);iota(order.begin(),order.end(),0);
      stable_sort(order.begin(),order.end(),[&](int a,int b){return rank[a]>rank[b];});
      order.resize(w);sort(order.begin(),order.end());assert(order[0]==0);
      for(int j=0;j<w;j++){
         int k=order[j],z=i*f.n+k,row=i*w+j;newrow[k]=row;
         int p=j?newrow[f.p[z]-i*f.n]:-1;
         assert(!j||p>=i*w);
         if(j)g.children[p].push_back(row);
         g.id[row]=f.id[z];g.p[row]=p;g.depth[row]=f.depth[z];g.nBound[row]=f.nBound[z];
         copy_n(f.h.data()+z*D,D,g.h.data()+row*D);
      }
   }
   permute(g);return g;
}
static void prefix(const vector<int>& truth,const vector<int>& shortpath){
   int z=0;
   for(int a:shortpath){
       if(a==-1){while(truth.at(z)!=-1)z++;z++;}
       else assert(a==truth.at(z++));
   }
   assert(z==truth.size());
}
int main(int argc,char**argv){
 @autoreleasepool {
   int reps=argc>1?atoi(argv[1]):2,limit=argc>2?atoi(argv[2]):16;
   Metal g;Bench e;TensorHead p(g,e);Decoder body(e,p);
   cout<<"dim,kind,batch,request,rep,mode,tile,budget,maximum,active,needed,wall,gpu,mismatch\n";
   for(string kind:{"latebeam","latebinary"}){
      Forest original(kind,e.maxw);
      vector<int> budgets={4,8,16,31};if(original.n>31)budgets.push_back(original.n);
      map<int,Forest> cases;for(int w:budgets)cases.emplace(w,choose(kind,original,w));
      for(int B:{1,4})for(int s=0;s<limit;s+=B)@autoreleasepool{
         vector<int> truth;
         mt19937 rng(s+37*B+original.n*51);
         vector<pair<int,int>> order;
         for(int tile:{16,32,64})for(int w:budgets)order.emplace_back(w,tile);
         shuffle(order.begin(),order.end(),rng);
         for(int i=0;i<order.size();i++)if(order[i].first==original.n) {swap(order[i],order[0]);break;}
         for(auto [w,tile]:order)@autoreleasepool{
            p.set(tile);Trial c(e,p,cases.at(w),s,B);Branches a(e,c,body);
            auto base=a.tree(0,true);
            if(truth.empty())truth=base.path;
            prefix(truth,base.path);
            if(!s)a.tree(1);
            for(int rep=0;rep<reps;rep++)for(int arm=0;arm<2;arm++)@autoreleasepool{
               int mode=(arm+rep+s/B)%2;
               auto r=a.tree(mode);
               cout<<D<<','<<kind<<','<<B<<','<<s<<','<<rep<<','<<mode<<','<<tile<<','<<w<<','<<truth.size()-B<<','<<r.active<<','<<r.visited<<','<<r.wall<<','<<r.gpu<<','<<(base.path!=r.path)<<endl;
               assert(base.path==r.path);
            }
         }
      }
   }
 }
 return 0;
}
