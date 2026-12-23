// B6 screening study. At issue, an oracle identifies the most recent input
// load site and exact dynamic address. Old memory observations and branch
// labels are delayed by D. Only current_value also uses current load bytes.
// No address or dataflow availability assumptions are made for the oracle.
#include "refbp.h"
struct InputLoad{
 u64 pc=0,ea=0,value=0;int n=-1,size=0;
 bool valid()const{return n>=0;}
 u64 key()const{return scramble(ea)^(u64(size)<<48);}
};
struct Mem{
 u64 pc=0,value=0;int n=-1;bool write=false,known=false;
};
struct State{Mem mem;int version=0;u64 writer=0;};
struct MemU{int n;u64 id;Mem m;u64 ea;int size;};
struct Last{
 int n=-1;u64 pc=0;int version=0;bool t=false;
 bool valid()const{return n>=0;}
};
struct Pair{
 Last top,alt;
 void push(Last x){if(top.pc!=x.pc)alt=top;top=x;}
 Last other(u64 pc)const{return top.pc==pc?alt:top;}
};
enum Mode{PC,LOADPC,SLOT,SAME,SAME_CLEAN,OTHER_PC,OTHER_MAP,OTHER_CLEAN,OTHER_LINE,OLD_VAL,NOW_VAL,WRITER,MUTATE,ACCESS,END};
static constexpr const char *names[]={"pc","loadpc","slot","same","same_clean","peer","map","map_clean","line","old_value","current_value","writer","mutated","recent_access"};
struct Sample{
 int n,category;
 u64 pc,object,line;int version;
 bool taken,base;
 array<u64,END> key{};
 array<int,END> vote;
};
struct Row{
 long count=0,miss=0,offer=0,disagree=0,right=0,wrong=0;
 void add(bool t,bool base,int p){
    count++;miss+=t!=base;
    if(p<0)return;
    offer++;if(p==base)return;
    disagree++;right+=p==t;wrong+=p!=t;
 }
};
struct Counter{
 int8_t value=0;
 int guess()const{return value==0?-1:value>0;}
 void add(bool t){value=clamp(value+(t?1:-1),-7,7);}
};
struct Chooser{
 int8_t bins[END][6]{};
 void update(Sample&s){
   for(int k=0;k<END;k++){
     int p=s.vote[k];if(p<0||p==s.base)continue;
     auto&v=bins[k][s.category];
     v=clamp(v+(p==s.taken?1:-1),-8,15);
   }
 }
};
enum Group{ALL,KNOWN,LATE,FRESH,NEWPEER,READVAL,END_GROUP};
static const char*group[]={"all","early","late","new_pc_ea","new_pc_ea_peer","old_val_same"};
struct Predicate{
 int delay,start;bool values;
 unordered_map<u64,State> mem;
 unordered_map<u64,Pair> branch,line;
 unordered_map<u64,Last> same;
 unordered_map<u64,Chooser> choices;
 array<unordered_map<u64,Counter>,END> votes;
 deque<MemU> updates;
 deque<Sample> labels;
 Row score[END_GROUP][END][2];
 long total=0,err=0,coverage=0,cov_err=0,old=0,equal=0;
 int store_exact=0;
 Predicate(int d,int f,int w):delay(d),start(f),values(w!=64){}
 static u64 id(u64 pc,u64 obj){return scramble(pc)^obj;}
 void drain(int now){
   while(!updates.empty()&&updates.front().n+delay<=now){
     auto&e=updates.front();
     auto&s=mem[e.id];
     if(e.m.write){s.version++;s.writer=e.m.pc;}
     s.mem=e.m;updates.pop_front();
   }
   while(!labels.empty()&&labels.front().n+delay<=now){
     auto&s=labels.front();
     choices[s.pc].update(s);
     for(int k=0;k<END;k++)if(s.key[k])votes[k][s.key[k]].add(s.taken);
     Last x{s.n,s.pc,s.version,s.taken};
     branch[s.object].push(x);line[s.line].push(x);same[id(s.pc,s.object)]=x;
     labels.pop_front();
   }
 }
 void observe(const Macro&a,int i,Reference::Guess g,InputLoad origin){
   if(i>=start){total++;err+=a.taken!=g.pred;}
   if(!origin.valid()||i-origin.n>256)return;
   if(i>=start){coverage++;cov_err+=a.taken!=g.pred;}
   Sample s{};s.n=i;s.pc=a.pc;s.taken=a.taken;s.base=g.pred;
   s.category=g.pred+2*g.confidence;s.object=origin.key();s.line=origin.ea>>6;
   s.vote.fill(-1);
   auto last=branch[s.object].other(a.pc);
   auto prev=same[id(a.pc,s.object)];
   auto near=line[s.line].other(a.pc);
   auto&status=mem[s.object];s.version=status.version;
   auto&src=status.mem;
   auto lookup=[&](Mode k,u64 arg){
     u64 h=id(a.pc,scramble(arg));s.key[k]=h;
     auto it=votes[k].find(h);if(it!=votes[k].end())s.vote[k]=it->second.guess();
   };
   lookup(PC,0);lookup(LOADPC,origin.pc);lookup(SLOT,origin.ea&255);
   if(prev.valid()){
     s.vote[SAME]=prev.t;
     if(prev.version==status.version)s.vote[SAME_CLEAN]=prev.t;
   }
   if(last.valid()){
     auto peer=(last.pc<<1)|last.t;
     s.vote[OTHER_PC]=last.t;lookup(OTHER_MAP,peer);
     if(last.version==status.version)lookup(OTHER_CLEAN,peer);
     lookup(MUTATE,peer^scramble(last.version!=status.version?status.writer:0));
   }
   if(near.valid())lookup(OTHER_LINE,(near.pc<<1)|near.t);
   if(status.writer)lookup(WRITER,status.writer);
   bool prior=src.n>=0&&src.n<origin.n;
   bool val=prior&&src.known&&values;
   if(prior)lookup(ACCESS,(src.pc<<7)|(u64(src.write)<<6)|bit_width(unsigned(i-src.n)));
   if(val){lookup(OLD_VAL,src.value);if(i>=start){old++;equal+=src.value==origin.value;store_exact+=src.write;}}
   if(values)lookup(NOW_VAL,origin.value);
   if(i>=start){
     bool early=i-origin.n>=delay;
     bool use[END_GROUP]={true,early,!early,!prev.valid(),!prev.valid()&&last.valid(),val&&src.value==origin.value};
     auto&ch=choices[a.pc];
     for(int j=0;j<END_GROUP;j++)if(use[j])for(int k=0;k<END;k++){
       int p=s.vote[k];
       score[j][k][0].add(a.taken,g.pred,p);
       score[j][k][1].add(a.taken,g.pred,ch.bins[k][s.category]>=4?p:-1);
     }
   }
   labels.push_back(s);
 }
 void report(const char*name){
   for(int j=0;j<END_GROUP;j++)for(int k=0;k<END;k++){
      auto u=score[j][k][0],v=score[j][k][1];
      printf("%s,%s,%s,%ld,%ld,%ld,%ld,%ld,%ld,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",name,group[j],names[k],total,err,coverage,cov_err,old,equal,store_exact,u.count,u.miss,u.offer,u.right,u.wrong,v.right,v.wrong);
   }
 }
};
template<class Study> int run_study(int argc,char**argv){
 assert(argc==6);
 int width=atoi(argv[2]),count=atoi(argv[3]),delay=atoi(argv[4]);
 Input in(argv[1],width,count);
 Reference bp(delay);
 Study test(delay,count/3,width);
 InputLoad reg[256]{};
 for(int i=0;i<count;i++){
   auto*raw=in.bytes.data()+in.pos;auto a=in.next();
   test.drain(i);
   bool arm=!width,v2=width==512;
   auto op=arm?raw[8]:0;
   int skip=arm?9+((op==1||op==2)?10+(op==2):0)+(a.type!=NONE?1+8*a.taken:0):0;
   auto src=arm?raw+skip+1:raw+12;
   int ns=arm?raw[skip]:4;
   InputLoad origin;
   for(int j=0;j<ns;j++){
     u8 r=src[j];if(!arm&&(!r||r==26))continue;
     if(reg[r].n>origin.n)origin=reg[r];
   }
   auto rd=[](const u8*p,int size=8){u64 t=0;memcpy(&t,p,size);return t;};
   bool read=arm?op==1:rd(raw+32)!=0;
   bool store=arm?op==2:rd(raw+16)!=0;
   InputLoad loaded{};
   if(read||store){
     for(int k=0;k<(arm?1:6);k++){
       bool write=arm?store:k>=4;
       int j=arm?0:k%4;
       u64 ea=arm?a.addr:rd(raw+(write?16:32)+j*8);if(!ea)continue;
       int size=arm?raw[17]:v2?raw[112+k]:1;
       if(size<=0||size>8||!has_single_bit(unsigned(size)))continue;
       bool valid=!arm||(a.nout==1&&!raw[18]&&a.dst[0]<32);
       bool known=v2||(arm&&!write&&valid);
       u64 value=0;
       if(v2)value=rd(raw+128+64*k,size);
       if(arm&&!write&&known)value=a.value[0]&(~u64(0)>>(64-8*size));
       InputLoad item{a.pc,ea,value,i,size};
       if(!write&&k==0&&valid)loaded=item;
       test.updates.push_back({i,item.key(),Mem{a.pc,value,i,write,known},ea,size});
     }
   }
   if(a.type!=NONE){
     auto g=bp.at(a,i);
     if(a.type==COND)test.observe(a,i,g,origin);
   }
   if constexpr(requires{test.capture(a,src,ns,loaded,read);})test.capture(a,src,ns,loaded,read);
   if(read)origin=loaded;
   for(int k=0;k<a.nout;k++){
      auto r=a.dst[k];if(arm&&r==65)continue;
      if(arm&&op==2)reg[r]={};else reg[r]=origin;
   }
 }
 if(!width)assert(in.pos==in.bytes.size());
 test.report(argv[5]);
 return 0;
}
#ifndef B6_LIB
int main(int argc,char**argv){return run_study<Predicate>(argc,argv);}
#endif
