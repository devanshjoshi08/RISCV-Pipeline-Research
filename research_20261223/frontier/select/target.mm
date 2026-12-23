#include "model.hh"
int main(int argc,char**argv){
 @autoreleasepool {
   int reps=argc>1?atoi(argv[1]):1,limit=argc>2?atoi(argv[2]):16;
   int tile=argc>3?atoi(argv[3]):32;
   Metal g;Bench e;TensorHead p(g,e);Decoder body(e,p);p.set(tile);
   cout<<"dim,kind,batch,request,rep,mode,tile,rows,active,needed,launches,wall,gpu,mismatch,relative,firstTime,first\n";
   for(string kind:{"latebeam","latebinary"}){
      Forest f(kind,e.maxw);permute(f);
      for(int B:{1,4})for(int s=0;s<limit;s+=B)@autoreleasepool{
         Trial c(e,p,f,s,B);Branches a(e,c,body);
         auto truth=a.tree(0,true);
         if(!s){a.tree(1);a.chain();}
         for(int rep=0;rep<reps;rep++){
           for(int arm=0;arm<3;arm++)@autoreleasepool{
             int mode=(arm+rep+s/B)%3;
             double firstTime=0;int first=0;Stats r;
             if(mode==2){auto q=a.chain();firstTime=q.firstTime;first=q.first;r=std::move(q.st);}
             else r=a.tree(mode);
             cout<<D<<','<<kind<<','<<B<<','<<s<<','<<rep<<','<<mode<<','<<tile<<','<<r.rows<<','<<r.active<<','<<r.visited<<','<<r.launches<<','<<r.wall<<','<<r.gpu<<','<<(truth.path!=r.path)<<','<<a.rel<<','<<firstTime<<','<<first<<endl;
             assert(truth.path==r.path);
           }
         }
      }
   }
 }
 return 0;
}
