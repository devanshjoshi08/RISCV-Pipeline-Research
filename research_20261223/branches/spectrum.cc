#include "refbp.h"
struct Site{
 int n=0,train=0,dev=0,test=0,miss_test=0,miss_train=0,miss_dev=0,taken=0,pre=0,toggle=0,branches=0,loads=0;
 int miss_conf[3]={},cold[6]={};int nconf[3]={};
 long prod=0,testprod=0;
 bool pred=false,last=false;
};
int main(int argc,char **argv){
 assert(argc==7);
 int width=atoi(argv[2]),count=atoi(argv[3]),delay=atoi(argv[4]);
 Input in(argv[1],width,count);
 Reference bp(delay,true,atoi(argv[5]));
 map<u64,Site> sites;
 for(int i=0;i<count;i++){
  auto a=in.next();
  if(a.type==NONE)continue;
  auto g=bp.at(a,i);if(a.type!=COND)continue;
  auto &s=sites[a.pc]; auto m=g.pred!=a.taken;
  if(i<count/3){s.train++;s.miss_train+=m;}
  else if(i<2*count/3){s.dev++;s.miss_dev+=m;}
  else {
    s.test++;s.miss_test+=m;
    s.miss_conf[g.confidence]+=m;s.nconf[g.confidence]++;
    s.taken+=a.taken;s.pre+=g.pred;
    s.toggle+=(s.test>1&&s.last!=a.taken);s.last=a.taken;
    int idx=s.n<1?0:s.n<4?1:s.n<16?2:s.n<64?3:s.n<256?4:5;
    s.cold[idx]+=m;
  }
  s.n++;
 }
 for(auto &[pc,s]:sites){
   if(!s.test)continue;
   printf("%s,%llx,%d,%d,%d,%d,%d,%d,%d,%d,%d",argv[6],(unsigned long long)pc,s.train,s.miss_train,s.dev,s.miss_dev,s.test,s.miss_test,s.taken,s.pre,s.toggle);
   for(auto z:s.miss_conf)printf(",%d",z);
   for(auto z:s.nconf)printf(",%d",z);
   for(auto z:s.cold)printf(",%d",z);
   printf("\n");
 }
}
