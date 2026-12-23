#pragma once
// Retrospectively select an ideal response by exact target PC and optional
// previous packet. This permits unlimited targets per primary context. Label
// updates occur only via the reference's delayed FIFO callback. No outcomes
// after the lookup enter that response. Packets use corrected path boundaries.
namespace allpos{
constexpr int D=4,C=2,L=4,H=4,M=1024;
constexpr int depth[L]={0,2,8,32};
struct Cell{
  int8_t ctr=0;u8 count=0;
  bool pred()const{return ctr>=0;}
  bool strong()const{return count>=2&&abs(2*ctr+1)>=5;}
  void add(bool x){if(!count)ctr=x?0:-1;else ctr=clamp(int(ctr)+(x?1:-1),-4,3);if(count<255)count++;}
};
struct Packet{u64 pc=0,prefix[L]{},symbol=0;int start=0,end=0;};
struct Snapshot{
 int id=0;Cell seen[C][D][L];
};
struct Score{
 long long n=0,base=0,fixed=0,older=0,either=0,any=0,ref=0,upgrade=0,fixed_new=0,opp=0,fix=0,hurt=0,missing=0,found=0,wins=0,loss=0,shifts=0,oldfresh=0;
 void print(const char*name,int mode,int sec,int limit,int packets,int gaps){
   fprintf(stderr,"\nBUNDLE,%s,%d,%d,%d,%d,%d",name,mode,sec,limit,packets,gaps);
   for(auto t:{n,base,fixed,older,either,any,ref,upgrade,fixed_new,opp,fix,hurt,missing,found,wins,loss,shifts,oldfresh})fprintf(stderr,",%lld",t);
   fprintf(stderr,"\n");
 }
};
struct Reuse{
 vector<Packet> path;
 vector<int> owner;
 vector<Branch> const *events;
 unordered_map<u64,Cell> counters[C][L],bim;
 Snapshot queue[M]{};
 int current=-1,gaps=0;
 Score sc[C][4]{};
 void setup(const Front&f){
   events=&f.v;owner.resize(f.v.size()+1);
   auto start=[&](u64 pc){path.push_back({});path.back().pc=pc;};
   if(!f.v.size())return;
   start((f.v[0].pc>>f.shift)&~31ULL);
   for(auto&e:f.v){
      u64 pc=e.pc>>f.shift,group=pc>>5,now=path.back().pc>>5;
      if(group<now||group>now+256){gaps++;start(group<<5);}
      else for(u64 i=now+1;i<=group;i++)start(i<<5);
      auto&p=path.back();
      if(!p.start)p.start=e.id;
      p.end=e.id+1;owner[e.id]=int(path.size())-1;
      // Uncovered NTs leave no history. A taken edge ends this packet.
      if(e.tk)start(e.next>>f.shift);
   }
   for(int i=0;i<int(path.size());i++){
      auto&p=path[i];u64 hash=scramble(p.pc);
      p.symbol=scramble(hash^(i+1<int(path.size())?path[i+1].pc:0));
      int q=0;
      for(int h=0;h<=32;h++){
        if(h&&i>=h)hash=scramble(hash^path[i-h].symbol);
        if(h==depth[q]){p.prefix[q++]=hash;if(q==L)break;}
      }
   }
 }
 u64 key(int a,int target,const Branch&e,int c,int l)const{
   u64 tag=e.pc;
   if(c)tag^=path[target-1].symbol;
   return scramble(path[a].prefix[l]^scramble(tag));
 }
 void issue(int id){
   int t=owner[id];
   while(current<t){
     int a=++current;
     for(int d=0;d<D;d++){
       int target=a+H+d;
       if(target>=int(path.size()))break;
       auto&p=path[target];
       for(int j=p.start;j<p.end;j++){
         auto&e=(*events)[j-1];if(e.type!=COND||!e.hit)continue;
         auto&v=queue[j&(M-1)];
         if(v.id!=j){v=Snapshot{};v.id=j;}
         for(int c=0;c<C;c++)for(int l=0;l<L;l++){
           auto&table=counters[c][l];auto it=table.find(key(a,target,e,c,l));
           if(it!=table.end())v.seen[c][d][l]=it->second;
         }
       }
     }
   }
 }
 void update(const Branch&e){
   if(!e.hit)return;
   int t=owner[e.id];bim[e.pc].add(e.tk);
   if(t<H)return;
   for(int c=0;c<C;c++)for(int l=0;l<L;l++)counters[c][l][key(t-H,t,e,c,l)].add(e.tk);
 }
 void score(const Branch&e,bool ref){
   int t=owner[e.id];
   if(t<H+D-1)return;
   auto&s=queue[e.id&(M-1)];assert(s.id==e.id);
   auto b=bim.find(e.pc);bool base=b==bim.end()?false:b->second.pred();
   for(int c=0;c<C;c++){
     int rank[D];fill(rank,rank+D,-1);
     for(int l=0;l<L;l++)for(int d=0;d<D;d++)if(s.seen[c][d][l].count)rank[d]=l;
     for(int limit:{0,1,2,3}){
       int r=limit;
       while(r>=0&&!s.seen[c][0][r].count)r--;
       bool pred=r<0?base:s.seen[c][0][r].pred();
       int shift=0;int best=r,old=-1,oldindex=0;
       for(int d=1;d<D;d++){
          int i=limit;while(i>=0&&!s.seen[c][d][i].count)i--;
          if(i>old){old=i;oldindex=d;}
          if(i>best){best=i;shift=d;}
       }
       bool backup=old<0?base:s.seen[c][oldindex][old].pred();
       bool any=shift?backup:pred;
       bool older=r<0?backup:pred;
       bool armed=shift&&s.seen[c][shift][best].strong();
       bool either=armed?backup:pred;
       auto&v=sc[c][limit];
       v.n++;v.base+=base!=e.tk;v.fixed+=pred!=e.tk;v.older+=older!=e.tk;
       v.either+=either!=e.tk;v.any+=any!=e.tk;v.ref+=ref!=e.tk;
       v.upgrade+=shift!=0;v.shifts+=armed;
       v.missing+=r<0;v.found+=r<0&&old>=0;
       v.fixed_new+=r>=0&&!s.seen[c][0][r].strong();
       v.oldfresh+=armed&&r<0;
       if(armed&&backup!=pred){v.wins+=pred!=e.tk;v.loss+=backup!=e.tk;}
       if(armed&&backup!=ref){v.opp++;v.fix+=ref!=e.tk;v.hurt+=backup!=e.tk;}
     }
   }
 }
 void dump(const char*name,int mode){
   for(int c=0;c<C;c++)for(int l=0;l<L;l++)sc[c][l].print(name,mode,c,depth[l],int(path.size()),gaps);
 }
};
}
