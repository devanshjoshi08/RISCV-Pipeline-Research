// Diagnostic on macro-only branch features. Sources contain no split uops.
// Inputs are never used until at least lag architectural instructions old.
// TAGE history follows prior actual branches only. All tuning uses the first
// two thirds with purged boundaries. The third is untouched until scoring.
#include "refbp.h"
constexpr int W=32;
enum Group{HISTORY,WRITER,AGE,RANDOM,BRANCH,STABLE,VALUE,LOAD,STRUCT,END};
static const char *names[]={"history","writer","age","random","branch","stable","value","load","struct"};
using Set=array<u8,W>;
struct Sample{
 array<Set,END> f;
 bool miss,pred;
 u8 confidence;
 int n;
};
struct Count{
 int flip=0,gain=0;
 void update(const Sample&o,bool fire){flip+=fire;gain+=fire*(o.miss?1:-1);}
 double score()const{return gain-2*sqrt(flip);}
};
struct Rule{
 int g=-1,j=0;
 bool bit[512]{};
 int key(const Sample&o)const{return (o.f[g][j]<<1)+o.pred;}
 Count fit(const vector<Sample>&v,int cutoff,int stop){
   // For each value-prediction pair choose only if unambiguous in fit.
   int h[512]={},n[512]={};
   for(auto&o:v){
    if(o.n>=cutoff)break;
    int k=key(o);h[k]+=o.miss?1:-1;n[k]++;
   }
   for(int k=0;k<512;k++)bit[k]=h[k]>=4&&n[k]>=8;
   Count c;
   if(stop>cutoff){
    for(auto&o:v)if(o.n>=cutoff+hold&&o.n<stop)c.update(o,bit[key(o)]);
   }
   return c;
 }
 static inline int hold=0;
};
struct Context{
 struct Entry{int n=0;u64 pc=0,addr=0,val=0;};
 Entry writes[W],random[W],br[W],stable[W],loads[W];
 int version[W]{},lag,seed;
 bool arm;
 Context(int l,int s,bool a):lag(l),seed(s),arm(a){}
 deque<pair<int,Macro>> delayed;
 u64 ghr=0,ph=0,st=0,err=0;
 u64 stack[128]={};
 int sp=0,run=0,nt=0,tk=0;
 struct Branch{int last=0,run=0,n=0;u64 local=0;};
 unordered_map<u64,Branch> hist;
 void apply(const Macro&a,int i){
   u64 h=scramble(a.pc+seed);
   if(a.type!=NONE){
     br[h%W]={i,scramble(a.pc)^a.taken};
     // A summary of last directional control-flow events in PC bins.
     if(a.type==COND)stable[h%W]={i,scramble(a.pc)^a.taken};
   }
   if(a.load)loads[h%W]={i,a.pc,a.addr,a.value[0]};
   for(int k=0;k<a.nout;k++){
    unsigned j=a.dst[k];
    if(j>=W)continue;
    writes[j]={i,a.pc,a.addr,a.value[k]};
    random[h%W]=writes[j];
   }
 }
 void tick(const Macro&a,int i){
   while(!delayed.empty()&&delayed.front().first+lag<=i){
     apply(delayed.front().second,delayed.front().first);delayed.pop_front();
   }
   if(a.nout||a.load||a.type!=NONE)delayed.emplace_back(i,a);
 }
 Sample snap(const Macro&a,int i,Reference::Guess p){
   Sample o{};o.n=i;o.miss=p.pred!=a.taken;o.pred=p.pred;o.confidence=p.confidence;
   auto &s=hist[a.pc];auto &z=o.f[HISTORY];
   z[0]=0;z[1]=ghr;z[2]=s.local;z[3]=ph;z[4]=err;z[5]=s.n;z[6]=s.run;
   z[7]=bit_width(unsigned(i-s.last));z[8]=i-s.last;z[9]=run;z[10]=nt;z[11]=tk;
   z[12]=scramble(ghr&0xffff);z[13]=scramble(s.local&0xffff);z[14]=scramble(ph&0xffff);z[15]=(ghr&15)|((s.local&15)<<4);
   z[16]=scramble(ghr);z[17]=scramble(s.local);z[18]=scramble(ph);z[19]=scramble(st);
   z[20]=scramble(stack[(sp-1)&127]);z[21]=scramble(stack[(sp-2)&127]);z[22]=scramble(stack[(sp-3)&127]);
   z[23]=p.confidence;z[24]=bit_width(unsigned(abs(p.sum)));z[25]=cbp2016_tage_sc_l.HitBank;
   z[26]=scramble(ghr>>8);z[27]=scramble(s.local>>8);z[28]=sp;z[29]=ghr&15;z[30]=s.local&15;z[31]=ph&15;
   for(int j=0;j<W;j++){
    auto &r=writes[j];auto &l=loads[j];
    o.f[WRITER][j]=scramble(r.pc);
    o.f[AGE][j]=bit_width(unsigned(i-r.n));
    o.f[RANDOM][j]=scramble(random[j].pc);
    o.f[BRANCH][j]=br[j].pc;
    o.f[STABLE][j]=stable[j].pc;
    // On SPEC26 this is only a load-data proxy, never a reconstructed RF.
    o.f[VALUE][j]=bit_width(r.val);
    o.f[LOAD][j]=l.addr;
    o.f[STRUCT][j]=scramble(l.pc)^bit_width(unsigned(i-l.n));
   }
   return o;
 }
 void after(const Macro&a,int i,bool miss){
   if(a.type==COND){
    auto &s=hist[a.pc];
    s.run=((s.local&1)==a.taken)?s.run+1:1;s.n++;s.last=i;s.local=s.local*2+a.taken;
    run=(ghr&1)==a.taken?run+1:1;tk=a.taken?tk+1:0;nt=a.taken?0:nt+1;
    ghr=ghr*2+a.taken;err=err*2+miss;
   }
   if(a.type==CALL||a.type==ICALL){stack[sp++&127]=a.pc;st=st*101+a.pc;}
   if(a.type==RET)sp--;
   ph=ph*29+scramble(a.pc)+a.taken;
 }
};
int main(int argc,char **argv){
 assert(argc==9);
 int width=atoi(argv[2]),count=atoi(argv[3]),delay=atoi(argv[4]),lag=atoi(argv[5]),seed=atoi(argv[6]),shift=atoi(argv[7]);
 assert(lag>0);
 Input in(argv[1],width,count);
 Reference bp(delay,true,shift);
 Context ctx(lag,seed,width==0);
 Rule::hold=delay;
 unordered_map<u64,vector<Sample>> pcs;
 long total=0,miss=0;
 for(int i=0;i<count;i++){
   auto a=in.next();ctx.tick(a,i);
   if(a.type==NONE)continue;
   auto g=bp.at(a,i);
   if(a.type==COND){
     auto sample=ctx.snap(a,i,g);
     pcs[a.pc].push_back(sample);
     total++;miss+=sample.miss;
   }
   ctx.after(a,i,g.pred!=a.taken);
 }
 if(!width)assert(in.pos==in.bytes.size());
 int train_end=count/3,val_end=2*count/3;
 long nt=0,mt=0;
 for(auto &[pc,v]:pcs){
   int training_miss=0,ntest=0,mtest=0;
   for(auto &o:v){
      if(o.n<train_end-delay)training_miss+=o.miss;
      if(o.n>=val_end){ntest++;mtest+=o.miss;}
   }
   nt+=ntest;mt+=mtest;
   if(training_miss<4||ntest==0)continue;
   for(int g=0;g<END;g++){
     Count best;Rule choice;
     for(int j=0;j<W;j++){
       Rule rule{g,j};
       auto metric=rule.fit(v,train_end-delay,val_end-delay);
       if(metric.score()>best.score()){best=metric;choice=rule;}
     }
     if(choice.g<0)continue;
     Count test=choice.fit(v,val_end-delay,count);
     printf("%s,%llx,%s,%d,%d,%d,%d,%d,%d,%d\n",argv[8],(unsigned long long)pc,names[g],choice.j,ntest,mtest,best.flip,best.gain,test.flip,test.gain);
   }
 }
 printf("%s,0,base,0,%ld,%ld,%ld,%ld,%ld,%ld\n",argv[8],nt,mt,total,miss,bp.resets,bp.saturated);
}
