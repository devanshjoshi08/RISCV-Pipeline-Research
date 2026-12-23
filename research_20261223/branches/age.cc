#include "refbp.h"
struct Site{
 int n=0,ones=0,last_seq=-1,run=0,flips=0,seen=0;
 bool last=0;
};
struct Score{
 long n=0,wrong=0,ntmiss=0,orac=0,mono=0,mirror=0,majority=0,previous=0,known=0,knownmono=0,priors=0,old=0,newv=0,knowncal=0,knownmaj=0;
};
struct Event{
 int seq;
 u64 pc;
 bool label,p;
 int key,lo;
};
int bucket(unsigned n){return n<2?n:n<4?2:n<8?3:n<16?4:n<32?5:n<64?6:n<128?7:n<256?8:9;}
int main(int argc,char **argv){
 assert(argc==7);
 int width=atoi(argv[2]),count=atoi(argv[3]),delay=atoi(argv[4]);
 Input in(argv[1],width,count);
 Reference bp(delay,true,atoi(argv[5]));
 unordered_map<u64,Site> state;
 deque<Event> queue;
 Score out[2][10][4]={};
 int conf[32768]={},conf2[1024]={};
 auto drain=[&](int n){
  while(!queue.empty()&&queue.front().seq+delay<=n){
    auto e=queue.front();queue.pop_front();
    auto &s=state[e.pc];s.flips+=s.n&&s.last!=e.label;s.run=s.last==e.label?s.run+1:1;
    s.n++;s.ones+=e.label;s.last=e.label;s.last_seq=e.seq;
    for(auto t:{&conf[e.key],&conf2[e.lo]})*t=clamp(*t+(e.p!=e.label?1:-1),-31,31);
  }
 };
 for(int i=0;i<count;i++){
  auto a=in.next();if(a.type==NONE)continue;
  auto g=bp.at(a,i);if(a.type!=COND)continue;
  drain(i);
  auto &s=state[a.pc];s.seen++;
  const int num=s.n,zero=num-s.ones;
  bool mono=s.ones==0||zero==0,p=g.pred,t=a.taken;
  int kind=!num?0:s.ones==0?1:zero==0?2:3;
  int lead=s.ones-zero;
  bool majority=lead==0?p:lead>0;
  int lg=bucket(num);
  int lo=(((lg*4+kind)*3+g.confidence)*2+p);
  int key=(((lo*4+(num==0?3:majority==p?0:abs(lead)*2>=num?1:2))*2+(p==s.last))*4+min(3,bucket(s.run)))*4+min(3,abs(g.sum)/32);
  assert(key>=0&&key<32768);
  bool q=conf[key]>=4||(conf[key]>-3&&conf2[lo]>=8);
  if(i>=count/3){
   auto&z=out[i>=2*count/3][lg][kind];
   z.n++;z.wrong+=p!=t;z.ntmiss+=t;
   z.orac+=s.ones&&p!=t;
   z.mono+=(num&&mono?s.last:p)!=t;
   z.mirror+=(num&&mono?s.last:num?p:false)!=t;
   z.majority+=majority!=t;z.previous+=(num?s.last:p)!=t;
   z.known+=(s.ones?p:false)!=t;
   z.knownmono+=(s.ones?mono?true:p:false)!=t;
   z.priors+=s.seen==1;
   z.old+=p!=t&&s.seen>1;z.newv+=(p^q)!=t;
   z.knowncal+=(s.ones?(p^q):false)!=t;
   z.knownmaj+=(s.ones?majority:false)!=t;
  }
  queue.push_back(Event{i,a.pc,t,p,key,lo});
  if(p!=t)drain(INT_MAX-delay);
 }
 for(int r=0;r<2;r++)for(int i=0;i<10;i++)for(int k=0;k<4;k++){
   auto z=out[r][i][k];if(!z.n)continue;
   printf("%s,%d,%d,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",argv[6],r,i,k,z.n,z.wrong,z.ntmiss,z.orac,z.mono,z.mirror,z.majority,z.previous,z.known,z.knownmono,z.priors,z.old,z.newv,z.knowncal,z.knownmaj);
 }
}
