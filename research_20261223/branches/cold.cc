// Cold-site direction transfer, using only preceding instructions and controls.
// No target, fallthrough length, input values or operand from the current branch.
#include "macro.h"
#include "refbp.h"
namespace cold {
static int scale=160,capacity=65536,qlearn=0,icache=0;
template<int ways>struct Bucket{
 u64 key[ways]{};
 bool hit(u64 id,bool insert){
   int i=0;while(i<ways&&key[i]!=id)i++;
   bool seen=i<ways;
   if(insert){
      if(i==ways)i--;
      for(;i;i--)key[i]=key[i-1];
      key[0]=id;
   }
   return seen;
 }
};
static Bucket<8> ic[1024];
static Bucket<4> btb[1024];
static bool filling=false;
static u64 active_line=~0ULL;
struct Prefix{u64 lengths=0,mixed=0;int span=0,age=0;bool eligible=false;};
static vector<Prefix> prepared;
static unordered_map<u64,int> lines;
static Prefix x;
void feed(const Macro&a,int n){
   auto [it,fresh]=lines.try_emplace(a.pc>>6,n);
   if(icache&&(a.pc>>6)!=active_line){
      active_line=a.pc>>6;
      filling=!ic[active_line&(icache*2-1)].hit(active_line,true);
   }
   if(a.type!=NONE){
      x.age=n-it->second;
      bool cover=btb[scramble(a.pc)&1023].hit(a.pc,a.taken);
      x.eligible=filling&&!cover;
      if(icache)x.age=filling?0:64;
      prepared.push_back(x);
      if(a.taken)filling=false;
      x.mixed=(x.mixed<<5)|(16+2*int(a.type)+a.taken);
      x.span=0;x.lengths=0;
   }else{
      // Dynamic next address reveals a preceding non-control length.
      u64 len=a.target-a.pc;
      if(len==0||len>15)x={};
      else{x.span++;x.lengths=(x.lengths<<4)|len;x.mixed=(x.mixed<<5)|len;}
   }
}
}
#include "prepared.h"
namespace cold {
enum Group{BASIC,PATH,LENGTH,REGION,PAIR,NGROUP};
struct Features{
 int n=0,end[NGROUP]{};array<u32,48> f{};
 void add(u64 z){assert(n<48);f[n]=scramble(z^scramble(n*31+1))&(capacity-1);n++;}
 void stop(Group g){end[g]=n;}
};
struct Context{
 int sp=0,bias=3,last=-1;u64 ip=0,to=0,prev=0,kind=0,dir=0,shape=0,gaps=0;
 deque<int> far,ind,farL,indL;
 void drop(int n){
    auto expire=[&](deque<int>&q,int lag){while(!q.empty()&&q.front()+lag<n)q.pop_front();};
    expire(far,100);expire(ind,100);expire(farL,1000);expire(indL,1000);
 }
 array<int,6> basic(){return {sp&127,bias,int(far.size()&127),int(ind.size()&127),int(farL.size()&127),int(indL.size()&127)};}
 Features get(u64 pc,const Prefix&z){
    Features f;
    f.add(0);for(auto i:basic())f.add(i);f.stop(BASIC);
    u64 span=pc-to,clamp_span=min(span,u64(256));
    f.add(kind);f.add(clamp_span);f.add(min(63,z.span));f.add(clamp_span*16+kind);
    f.add(dir&255);f.add(shape&65535);f.add(gaps&65535);f.add(prev);
    f.add(min(63,z.span)*16+kind);f.add((prev<<12)^(span<<4)^kind);f.add((dir&15)^(clamp_span<<4));
    f.add((pc>>6)==(ip>>6));f.add(z.age>=64);
    f.stop(PATH);
    for(int n:{4,8,12,16,24,32,48})f.add(z.lengths&((1ULL<<n)-1));
    for(int n:{10,15,20,30,40,60})f.add(z.mixed&((1ULL<<n)-1));
    f.add((z.lengths<<4)|kind);f.add(((z.mixed&1023)<<4)|(dir&15));f.stop(LENGTH);
    f.add(pc>>6);f.add(pc>>12);f.add(pc>>20);f.add(pc&63);f.stop(REGION);
    f.add(((pc>>16)<<16)|(z.lengths&65535));f.add(((pc>>12)<<12)|min(span,u64(4095)));
    f.add(((pc>>20)<<20)|(z.mixed&1048575));f.stop(PAIR);
    return f;
 }
 void push(const Control&e){
    if(e.type==CALL||e.type==ICALL)sp++;else if(e.type==RET)sp--;
    bool farB=max(e.pc,e.target)-min(e.pc,e.target)>4096;
    bool indir=e.type==ICALL||e.type==IJMP||e.type==RET;
    if(farB){far.push_back(e.n);farL.push_back(e.n);}
    if(indir){ind.push_back(e.n);indL.push_back(e.n);}
    if(e.type==COND){bias=clamp(bias+(e.taken?1:-1),0,7);dir=dir*2+e.taken;}
    kind=2*int(e.type)+e.taken;shape=(shape<<4)|kind;gaps=(gaps<<8)|min(e.pc-to,u64(255));
    prev=(e.target-e.pc)&4095;ip=e.pc;to=e.target;last=e.n;
 }
};
enum Model{NT,CSC,CSCCOLD,BASIS,GEOM,LEN,LENONLY,ADDR,ALL,ALLHOT,BIASSITE,BIAS16,COLDBI,TAG,CTAG,PREV,BIAS12,SKEW,FILTER,REFBP,N};
const char*names[]={"nt","csc","csccold","basis","geom","len","lenonly","addr","all","allhot","bim8","bim16","bim8cold","tag","tagcold","lastpc","bim12cold","skew","filter","ref"};
struct Table{
 int16_t v[65536]{},c[6][128]{};
 int csc(const array<int,6>&x,int d){
    int s=0;for(int i=0;i<6;i++){auto&z=c[i][x[i]];s+=z;if(d)z=clamp(int(z)+d,-256,255);}
    return s;
 }
 int eval(Model m,const Features&f,int d){
    int sum=0;
    for(int j=0;j<NGROUP;j++){
       if((j==PATH&&m==LENONLY)||(j==LENGTH&&m==ADDR)||(j==PAIR&&m==ADDR)|| (m==BASIS&&j>BASIC)||(m==GEOM&&j>PATH)|| ((m==LEN||m==LENONLY)&&j>LENGTH))continue;
       for(int k=j?f.end[j-1]:0;k<f.end[j];k++){
          auto&z=v[f.f[k]];sum+=z;
          if(d)z=clamp(int(z)+d,qlearn?-32:scale==160?-1024:-8192,qlearn?31:scale==160?1023:8191);
       }
    }
    return sum;
 }
};
struct Tagged{
 struct Way{int id=-1,val=0;};
 Way row[1024][2]{};int victim[1024]{};
 bool access(u64 pc,int d){
   u64 z=scramble(pc);int set=z&1023,id=(z>>10)&511;
   int way=row[set][0].id==id?0:row[set][1].id==id?1:-1;
   if(way<0){
      if(d<=0)return false;
      way=victim[set];row[set][way]={id,1};
   }
   auto&w=row[set][way];bool before=w.val>=2;
   if(d){w.val=clamp(w.val+d,0,3);victim[set]=1-way;}
   return before;
 }
};
struct Pending{u64 pc;int n;bool y,novel;array<int,6> basic;Features f;array<int,N> scores;};
struct Metric{
 int count=0,taken=0,miss=0,gain=0,cost=0;void inc(bool p,bool y){count++;taken+=y;miss+=p!=y;gain+=p&&y;cost+=p&&!y;}
};
struct Trial{
 Context context;
 Table table[N];deque<Pending> fifo;
 Tagged tagged[2];
 unordered_map<u64,bool> prior;
 int8_t bi[3][16384]{},straight[12288]{},skew[3][4096]{},filter[3][8192]{};
 int16_t tiny(u64 pc,int mode,int d){
   auto h=scramble(pc);auto&v=straight[h%12288];bool prev=v>0;
   int vote=0,hits=0;
   for(int j=0;j<3;j++){
      auto bit=(h>>(13*j))&8191;
      auto&s=skew[j][bit&4095];auto&b=filter[j][bit];
      vote+=2*s-1;hits+=b;
      if(d){
        s=clamp(int(s)+d,-1,2);
        if(d>0)b=1;
      }
   }
   if(d){
      v=clamp(int(v)+d,-1,2);
      if(d<0&&hits==3)for(int j=0;j<3;j++)filter[j][(h>>(13*j))&8191]=0;
   }
   return mode==0?prev:mode==1?vote>0:hits==3;
 }
 bool bim(int i,u64 pc,int d){
   auto&v=bi[i][scramble(pc)&(i==1?16383:8191)];bool p=v>=1;
   if(d)v=clamp(int(v)+d,-1,2);return p;
 }
 unordered_map<u64,int> occurrences;
 Metric score[4][N]{},marg[5][N]{},forward[3][N]{},fresh[2][N]{};
 void drain(int tick,int delay){
    while(!fifo.empty()&&fifo.front().n+delay<=tick){
       auto&p=fifo.front();int y=p.y?1:-1;
       prior[p.pc]=p.y;bim(0,p.pc,y);bim(1,p.pc,y);tagged[0].access(p.pc,y);
       if(p.novel){tiny(p.pc,0,y);bim(2,p.pc,y);tagged[1].access(p.pc,y);}
       table[CSC].csc(p.basic,y);if(p.novel)table[CSCCOLD].csc(p.basic,y);
       for(int i=BASIS;i<BIASSITE;i++)if(p.novel||i==ALLHOT){
          double margin=clamp(y*p.scores[i]/double(scale),-6.,6.);
          int d=qlearn?(p.scores[i]*y<=qlearn?y:0):int(round(12./(1.+exp(margin))))*y;
          if(d)table[i].eval(Model(i),p.f,d);
       }
       fifo.pop_front();
    }
 }
 void run(const BranchInput&in,int delay,const char*name,bool ref){
    Reference bp(delay,true,2);
    assert(in.ctrl.size()==prepared.size());size_t pos=0;
    for(auto&e:in.ctrl){
       auto&p=prepared[pos++];drain(e.n,delay);context.drop(e.n);bool guess=ref&&bp.at(e.unfold(),e.n).pred;
       if(e.type==COND){
          int occ=occurrences[e.pc]++;bool first=occ==0;
          if(icache)occ=p.eligible?0:2;
          auto&r=fifo.emplace_back();r.pc=e.pc;r.n=e.n;r.y=e.taken;r.novel=!occ;
          r.basic=context.basic();r.f=context.get(e.pc,p);r.scores[NT]=0;
          r.scores[CSC]=table[CSC].csc(r.basic,0);r.scores[CSCCOLD]=table[CSCCOLD].csc(r.basic,0);
          for(int i=BASIS;i<BIASSITE;i++)if(occ<=1||i==ALLHOT)r.scores[i]=table[i].eval(Model(i),r.f,0);
          if(e.n>=in.count/3&&occ<=1){
             r.scores[BIASSITE]=bim(0,e.pc,0);r.scores[BIAS16]=bim(1,e.pc,0);r.scores[COLDBI]=bim(2,e.pc,0);
             r.scores[TAG]=tagged[0].access(e.pc,0);r.scores[CTAG]=tagged[1].access(e.pc,0);
             r.scores[PREV]=prior[e.pc];r.scores[REFBP]=guess;
             for(int i=0;i<3;i++)r.scores[BIAS12+i]=tiny(e.pc,i,0);
             for(int i=0;i<N;i++){
               bool pred=r.scores[i]>0;
               score[occ?3:0][i].inc(pred,e.taken);
               if(!occ){
                 fresh[!first][i].inc(pred,e.taken);
                 score[1+(p.age>=64)][i].inc(pred,e.taken);
                 // Evaluation-only conservative BTFNT bound: remove all
                 // backward taken labels and retain all not-taken labels.
                 if(!e.taken||e.target>=e.pc){
                    forward[0][i].inc(pred,e.taken);
                    forward[1+(p.age>=64)][i].inc(pred,e.taken);
                 }
                 int thresholds[5]{1,2,3,4,8};
                 for(int t=0;t<5;t++)marg[t][i].inc(r.scores[i]>thresholds[t]*scale/4,e.taken);
               }
             }
          }
       }
       context.push(e);
    }
    for(int i=0;i<N;i++)assert(fresh[0][i].count+fresh[1][i].count==score[0][i].count);
    for(int j=0;j<14;j++)for(int i=0;i<(ref?N:REFBP);i++){
       auto&s=j<4?score[j][i]:j<9?marg[j-4][i]:j<12?forward[j-9][i]:fresh[j-12][i];
       printf("%s,%s,%d,%d,%d,%d,%d,%d\n",name,names[i],j,s.count,s.taken,s.miss,s.gain,s.cost);
    }
 }
};
}
int main(int argc,char**argv){
 assert(argc==11&&atoi(argv[2])>0);cold::icache=atoi(argv[9]);BranchInput in(argv[1],atoi(argv[2]),atoi(argv[3]));
 cold::scale=atoi(argv[5]);cold::capacity=1<<atoi(argv[7]);cold::qlearn=atoi(argv[8]);static cold::Trial t;t.run(in,atoi(argv[4]),argv[6],atoi(argv[10]));
}
