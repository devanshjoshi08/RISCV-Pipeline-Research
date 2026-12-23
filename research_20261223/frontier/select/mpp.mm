#include "mpp.hh"
int main(int argc,char**argv){
 @autoreleasepool {
   int reps=argc>1?atoi(argv[1]):2;
   int limit=argc>2?atoi(argv[2]):16;
   Metal g;Bench e;TensorHead p(g,e);
   cout<<"dim,kind,batch,request,rep,mode,tile,rows,active,needed,launches,wall,gpu,mismatch,probed,checked\n";
   for(string kind:{"latebeam","latebinary"}){
      Forest f(kind,e.maxw);permute(f);
      for(int B:{1,4})for(int s=0;s<limit;s+=B)@autoreleasepool{
         Trial c(e,p,f,s,B);
         p.set(16);auto truth=c.run(0);
         for(int k=0;k<3;k++){
            int tile=16<<((s/B+k)%3);p.set(tile);
            auto [a,b]=c.check();
            for(int rep=0;rep<reps;rep++){
               for(int arm=0;arm<3;arm++)@autoreleasepool{
                  int mode=(arm+rep+s/B+k)%3;
                  auto r=mode==2?c.chain():c.run(mode);
                  cout<<D<<','<<kind<<','<<B<<','<<s<<','<<rep<<','<<mode<<','<<tile<<','<<r.rows<<','<<r.active<<','<<r.visited<<','<<r.launches<<','<<r.wall<<','<<r.gpu<<','<<(truth.path!=r.path)<<','<<(arm||rep?0:a)<<','<<(arm||rep?0:b)<<endl;
               }
            }
         }
      }
   }
 }
 return 0;
}
