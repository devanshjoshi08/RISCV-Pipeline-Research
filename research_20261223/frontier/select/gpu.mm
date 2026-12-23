#include "gpucore.hh"
int main(int argc,char**argv){
 @autoreleasepool {
   int reps=argc>1?atoi(argv[1]):3;
   int limit=argc>2?atoi(argv[2]):16;
   Metal g;Bench e;Project p(g,e,252);
   cout<<"dim,kind,batch,request,rep,mode,rows,active,needed,launches,guard,retry,wall,gpu,mismatch\n";
   for(string kind:{"latebeam","latebinary"}){
      Forest f(kind,e.maxw);permute(f);
      for(int B:{1,4})for(int s=0;s<limit;s+=B)@autoreleasepool{
         Case c(e,p,f,s,B);
         auto truth=c.run(0);
         for(int rep=-1;rep<reps;rep++){
            for(int arm=0;arm<4;arm++)@autoreleasepool{
               int mode=(arm+rep+1+s/B)%4;
               auto r=mode==3?c.chain():c.run(mode);
               if(rep>=0)cout<<D<<','<<kind<<','<<B<<','<<s<<','<<rep<<','<<mode<<','<<r.rows<<','<<r.active<<','<<r.visited<<','<<r.launches<<','<<r.guard<<','<<r.retry<<','<<r.wall<<','<<r.gpu<<','<<(truth.path!=r.path)<<endl;
               if(mode<=1)assert(truth.path==r.path);
            }
         }
      }
   }
 }
 return 0;
}
