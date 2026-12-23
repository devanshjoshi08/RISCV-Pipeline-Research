#include "refbp.h"
int main(int argc,char** argv){
 assert(argc==7);
 int width=atoi(argv[2]),count=atoi(argv[3]);
 Input in(argv[1],width,count);
 Reference bp(atoi(argv[4]),atoi(argv[5]),atoi(argv[6]));
 long edges=0,cond=0,miss=0,hot=0,test=0;
 for(int i=0;i<count;i++){
   auto a=in.next();
   if(a.type==NONE)continue;
   edges++;
   auto p=bp.at(a,i);
   if(a.type!=COND)continue;
   cond++;miss+=a.taken!=p.pred;
   if(i>=count/3){test++;hot+=a.taken!=p.pred;}
 }
 if(!width)assert(in.pos==in.bytes.size());
 printf("%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",count,edges,cond,miss,test,hot,bp.resets,bp.saturated);
}
