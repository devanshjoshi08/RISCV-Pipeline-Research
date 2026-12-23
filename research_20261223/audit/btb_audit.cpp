// Independent reproduction on raw server gzip prefixes, no edge stream input.
// Counters describe retrospective reuse. No timing or speedup is inferred.
#include <zlib.h>
#include <array>
#include <vector>
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <string>
#include <unordered_map>
#include <algorithm>
#include <iostream>
#include <numeric>
using Word=uint64_t;
using Byte=uint8_t;
constexpr int S=8192,W=500000;
enum Type{DJ,IJ,CC,DC,IC,RT,OT,NO};
static bool direct(Type k){return k==DJ||k==CC||k==DC;}
struct Raw {Word pc;Byte branch,t,dst[2],src[4]; Word addresses[6];};
static_assert(sizeof(Raw)==64);
static Type decode(const Raw&r){
  if(r.dst[0]!=26&&r.dst[1]!=26)return NO;
  bool wsp=r.dst[0]==6||r.dst[1]==6;
  unsigned mask=0;
  for(auto reg:r.src)mask|=reg==0?0:reg==6?1:reg==25?2:reg==26?4:8;
  switch(mask){
    case 0: case 4:return DJ;
    case 8:return IJ;
    case 6: case 12: case 14:return wsp?OT:CC;
    case 5: return wsp?DC:OT;
    case 13:return wsp?IC:OT;
    case 1:case 3:case 9:case 11:return wsp?RT:OT;
    default:return OT;
  }
}
struct Edge {Word pc,to;int n,epoch;Type type;bool broken,taken,marked,actual;};
constexpr Word special_start=0xffffffff818011b0ull, special_end=0xffffffff81800ae7ull;
struct Episode { Word first=0,last=0,next=0,pc_hash=0;int start=0,end=0; };
struct Stream {
  std::vector<Episode> eps;
  int special_n=0,special_n856=0,special_count=0,special_count856=0,contiguous856=0;
  Word common_sig=0;
  int common_count=0;
  int n=0,roi[2]{},gap=0,plain=0,implied=0,nobr=0,omit=0,bad_nt=0,transition=0,repeats=0;
  std::array<int,8> hist{};
  std::vector<Edge> branches;
  explicit Stream(const char* name,int limit) {
    gzFile z=gzopen(name,"rb");assert(z);gzbuffer(z,1<<18);
    Raw a{},b{}; assert(gzread(z,&a,sizeof(a))==sizeof(a));
    int ep=0;bool broken=true;
    eps.push_back({a.pc});std::unordered_map<Word,int> pop;
    int consecutive=0;
    while(n<limit&&gzread(z,&b,sizeof(b))==sizeof(b)){
      assert(a.branch<=1&&a.t<=1&&a.pc&&b.pc);
      Type t=decode(a);hist[t]++;
      bool jump=t==NO?false:(t==CC||t==OT)?a.t:true;
      bool cut=!jump&&b.pc-a.pc>15, cross=(a.pc^b.pc)>>63;
      repeats+=!jump&&a.pc==b.pc;
      gap+=cut;bad_nt+=cut&&t==CC;
      transition+=cross;plain+=jump;
      implied+=jump&&!a.t;nobr+=a.branch&&t==NO;omit+=!a.branch&&t!=NO;
      if(t!=NO||a.branch)branches.push_back({a.pc,b.pc,n,ep,t,broken,jump,bool(a.branch),bool(a.t)});
      if(n>=W)roi[a.pc>>63]++;
      if(jump||cut)broken=cut;
      auto &v=eps.back();v.last=a.pc;v.next=b.pc;v.end=n+1;
      v.pc_hash=(v.pc_hash^a.pc)*0x100000001b3ull;
      if(cut||cross||n+1==limit){
        if(v.first==special_start&&n>=W){
          int m=v.end-std::max(v.start,W);special_n+=m;++special_count;
          if(v.end-v.start==856&&v.last==special_end&&v.next==special_start){
            special_n856+=m;++special_count856;
            int q=++pop[v.pc_hash];if(q>common_count){common_count=q;common_sig=v.pc_hash;}
            contiguous856=std::max(contiguous856,++consecutive);
          }else consecutive=0;
        }else consecutive=0;
        ++ep;eps.push_back({b.pc,0,0,0,n+1});
      }
      a=b;++n;
    }
    if(n<limit&&eps.back().first==special_start&&eps.back().end>W){special_n+=eps.back().end-std::max(W,eps.back().start);special_count++;}
    int ec=0;gzerror(z,&ec);assert(ec==Z_OK||ec==Z_BUF_ERROR||ec==Z_STREAM_END);gzclose(z);
    assert(n>W&&roi[0]+roi[1]==n-W);
  }
};
static Word scrambled(Word p){Word v=(p^(p>>30))*0xbf58476d1ce4e5b9ull;v=(v^(v>>27))*0x94d049bb133111ebull;return v^(v>>31);}
struct Item {Word pc=0,to=0;int version=0;bool operator==(const Item&) const=default;};
// A physical tag way is stable. The least timestamp is replaced; ties choose
// the initial highest empty way first to match the reference layout.
struct Cache {
 std::vector<Item> table;
 std::vector<int> ages;
 int mask;bool low;
 Cache(int cap,bool low):table(cap),ages(cap),mask(cap/8-1),low(low){}
 int index(Word pc) const {return int((low?pc:scrambled(pc))&mask)*8;}
 int find(Word pc)const{
   int start=index(pc);
   for(int k=start;k<start+8;k++)if(table[k].pc==pc)return k;
   return -1;
 }
 std::pair<int,bool> use(const Edge&e){
   int id=find(e.pc);bool hit=id!=-1;
   if(!hit){
     int base=index(e.pc);id=base;
     for(int j=base+1;j<base+8;j++)if(ages[j]<=ages[id])id=j;
     table[id].version++;
   }
   ages[id]=e.n+1;table[id].pc=e.pc;table[id].to=e.to;return {id,hit};
 }
};
struct Req { Edge e; int idx,prev,gen;bool hit,loop,loop3;Word to; };
enum Mode {Normal,User,Direct,Observed,Low,UserDirect,Kernel,Cap512,ExcludeEntry};
constexpr const char* names[]={"base","user","direct","observed","low","user_direct","kernel","l1_512","exclude_entry"};
using Counts=std::array<int,3>;
static std::vector<Req> requests(const Stream&stream,Mode mode){
 Cache l1(mode==Cap512?512:128,mode==Low),l2(S,mode==Low);
 std::vector<Req> r;std::unordered_map<Word,int> last;
 // Adjacent repetitions are diagnostics only. The nearest prior same-PC
 // distance must repeat an entire suffix without a discontinuity.
 constexpr Word base=0x13d29f874b1e76adull;
 std::array<Word,S+1> pw{};pw[0]=1;
 for(int k=1;k<=S;k++)pw[k]=pw[k-1]*base;
 std::vector<Word> sig{0};
 for(Edge e:stream.branches){
  if(mode==Observed){if(!(e.marked&&e.actual))continue;if(e.type==NO)e.type=OT;}
  else if(!e.taken)continue;
  if((mode==User||mode==UserDirect)&&(e.pc>>63))continue;
  if(mode==Kernel&&!(e.pc>>63))continue;
  if(mode==ExcludeEntry&&stream.eps[e.epoch].first==special_start)continue;
  if((mode==Direct||mode==UserDirect)&&!direct(e.type))continue;
  if(l1.use(e).second)continue;
  auto [id,hit]=l2.use(e);
  int i=r.size(),p=last[e.pc]-1;last[e.pc]=i+1;
  if(hit)assert(p>=0);
  Word prior=p<0?0:r[p].e.to;
  sig.push_back(sig.back()*base+scrambled(e.pc));
  int d=i-p;
  auto rep=[&](int q){return d<=S&&q>=2*d&&r[q-2*d].e.epoch==e.epoch&&sig[q]-sig[q-d]*pw[d]==sig[q-d]-sig[q-2*d]*pw[d];};
  bool loop=rep(i+1),tri=loop&&rep(i+1-d);
  r.push_back({e,id,p,l2.table[id].version,hit,loop,tri,prior});
 }
 return r;
}
struct Prediction {
  std::array<Item,8> row;
  std::array<Item,4> next;
  std::array<Word,8> log;
  int pos,epoch,n;
};
struct Counters {
 int miss=0,hit=0,broken=0,adj=0,row4=0,row8=0,any4=0,any8=0,next4=0,previous_hit=0,markov=0,log1=0,log4=0,log8=0;
 int after_call=0,after_ret=0,after_cond=0;
 int direct_hit=0,exact=0,direct_exact=0,unique=0,top1=0,top8=0,top32=0,repeated=0,triple=0,near=0;
 int valid4=0,exact4=0,lead4_8=0,lead4_16=0,lead4_32=0,exact_next=0,lead_next_16=0,exact8=0,lead8_16=0,lead8_32=0;
 int entry_hit=0,entry_exact4=0,entry_log8=0,entry_lead4_16=0,entry_markov=0,entry_next=0,entry856=0;
 int direct4=0,direct_next=0,direct8=0,clean_log=0,clean_log16=0,clean_log32=0,clean_markov=0,implicit=0,top_period=0,period_n=0;
 std::array<int,7> src{};
 std::unordered_map<Word,int> population;
 std::unordered_map<int,int> period;
 Word top_pc=0;
 void finish(){
    unique=population.size();
    std::vector<std::pair<int,Word>> vals;
    for(auto [p,n]:population)vals.emplace_back(n,p);
    if(unique){std::sort(vals.rbegin(),vals.rend());top1=vals.front().first;top_pc=vals.front().second;}
    for(int k=0;k<std::min(32,unique);k++){top32+=vals[k].first;if(k<8)top8+=vals[k].first;}
    for(auto [p,n]:period)if(n>period_n||(n==period_n&&p<top_period)){top_period=p;period_n=n;}
 }
 void print(){
#define D(k) std::cout<<#k<<'='<<k<<' '
   D(miss);D(hit);D(broken);D(adj);D(row4);D(row8);D(any4);D(any8);D(next4);D(previous_hit);D(markov);D(log1);D(log4);D(log8);
   D(after_call);D(after_ret);D(after_cond);D(direct_hit);D(exact);D(direct_exact);D(unique);D(top1);D(top8);D(top32);
   D(repeated);D(triple);D(near);D(valid4);D(exact4);D(lead4_8);D(lead4_16);D(lead4_32);D(exact_next);D(lead_next_16);
   D(exact8);D(lead8_16);D(lead8_32);D(direct4);D(direct_next);D(direct8);D(clean_log);D(clean_log16);D(clean_log32);
   D(clean_markov);D(implicit);D(entry_hit);D(entry_exact4);D(entry_log8);D(entry_lead4_16);D(entry_markov);D(entry_next);D(entry856);D(top_period);D(period_n);
   std::cout<<"top_pc=0x"<<std::hex<<top_pc<<std::dec<<' ';
   for(int k=0;k<7;k++)std::cout<<"src"<<k<<"="<<src[k]<<" ";
 }
};
static void simulate(const Stream& stream,const std::vector<Req>&r,Mode mode,int placement){
  std::vector<Item> slots(S);
  std::vector<int> physical(S),owner(S);std::iota(physical.begin(),physical.end(),0);owner=physical;
  std::array<Prediction,8> q{};
  int cursor=0,lastpos=-1;
  std::array<Counters,2> stats{};
  for(int i=0;i<int(r.size());i++){
    const auto &b=r[i];auto &e=b.e;
    int pos=physical[b.idx];
    bool hit=b.hit;
    assert(physical[owner[pos]]==pos&&slots[pos].pc== (hit?e.pc:slots[pos].pc));
    if(hit)assert(slots[pos].version==b.gen&&slots[pos].to==b.to);
    if(e.n>=W){
      auto &c=stats[e.pc>>63];c.miss++;c.broken+=e.broken;
      if(hit){
        const Episode &ep=stream.eps[e.epoch];
        bool special=ep.first==special_start;
        c.entry_hit+=special;c.entry856+=special&&ep.last==special_end&&ep.next==special_start&&ep.end-ep.start==856;
        c.hit++;c.src[e.type]++;c.population[e.pc]++;
        c.implicit+=!e.actual;
        bool d=direct(e.type);
        c.direct_hit+=d;c.exact+=e.to==b.to;c.direct_exact+=d&&e.to==b.to;
        c.repeated+=b.loop;c.triple+=b.loop3;
        if(b.loop)c.period[i-b.prev]++;
        if(i){
          auto &p=r[i-1];bool prev=p.hit;
          c.previous_hit+=prev;c.adj+=prev&&pos==(lastpos+1)%S;c.row4+=prev&&pos/4==lastpos/4;c.row8+=prev&&pos/8==lastpos/8;
          c.after_call+=p.e.type==DC||p.e.type==IC;c.after_ret+=p.e.type==RT;c.after_cond+=p.e.type==CC;
          c.near+=e.n-p.e.n<8;
          bool m=p.prev>=0&&p.prev+1<i&&r[p.prev+1].e.pc==e.pc;
          c.markov+=m;c.entry_markov+=m&&special;c.clean_markov+=m&&p.e.epoch==e.epoch&&p.e.epoch==r[p.prev+1].e.epoch&&p.e.epoch==r[p.prev].e.epoch;
        }
        bool a4=false,a8=false,n4=false,valid=false,l4=false,l8=false;
        int gap4=-1,gap8=-1,gapn=-1,gapl=-1;
        for(int j=std::max(0,i-8);j<i;j++){
          const Prediction &a=q[j&7];int dist=i-j;
          if(!r[j].hit)continue;
          bool clean=e.epoch==a.epoch;int lead=e.n-a.n;
          bool log=a.log[dist-1]==e.pc;
          c.log1+=dist==1&&log;l4|=dist<=4&&log;l8|=log;
          if(log&&clean&&r[r[j].prev].e.epoch==r[r[j].prev+dist].e.epoch&&r[r[j].prev+dist].e.to==e.to)gapl=std::max(gapl,lead);
          for(int k=0;k<8;k++){
            const auto &x=a.row[k];if(x.pc!=e.pc)continue;
            bool small=dist<=4&&k<4;
            a8=true;a4|=small;
            if(!clean||x.version!=b.gen)continue;
            valid|=small;
            if(x.to!=e.to)continue;
            gap8=std::max(gap8,lead);if(small)gap4=std::max(gap4,lead);
          }
          if(dist<=4)for(const auto &x:a.next)if(x.pc==e.pc){
            n4=true;if(clean&&x.version==b.gen&&x.to==e.to)gapn=std::max(gapn,lead);
          }
        }
        c.log4+=l4;c.log8+=l8;c.any4+=a4;c.any8+=a8;c.next4+=n4;c.valid4+=valid;
        c.exact4+=gap4>=0;c.lead4_8+=gap4>=8;c.lead4_16+=gap4>=16;c.lead4_32+=gap4>=32;
        c.exact_next+=gapn>=0;c.lead_next_16+=gapn>=16;c.exact8+=gap8>=0;c.lead8_16+=gap8>=16;c.lead8_32+=gap8>=32;
        c.direct4+=d&&gap4>=0;c.direct8+=d&&gap8>=0;c.direct_next+=d&&gapn>=0;
        if(special){c.entry_exact4+=gap4>=0;c.entry_log8+=gapl>=0;c.entry_lead4_16+=gap4>=16;c.entry_next+=gapn>=0;}
        c.clean_log+=gapl>=0;c.clean_log16+=gapl>=16;c.clean_log32+=gapl>=32;
      }
    }
    if(hit){
      auto &p=q[i&7];p.pos=pos;p.n=e.n;p.epoch=e.epoch;
      for(int d=0;d<8;d++){
        p.row[d]=slots[(pos/4*4+d%4)^(d>=4?4:0)];
        if(d<4)p.next[d]=slots[(pos+1+d)%S];
        p.log[d]=i-b.prev<=S&&b.prev+d+1<i?r[b.prev+d+1].e.pc:0;
      }
    }
    slots[pos]={e.pc,e.to,b.gen};lastpos=pos;
    if(placement==2||(!hit&&placement==1)){
       int other=owner[cursor];
       std::swap(slots[pos],slots[cursor]);std::swap(owner[cursor],owner[pos]);
       physical[b.idx]=cursor;physical[other]=pos;
       cursor=(cursor+1)%S;
    }
  }
  for(int k=0;k<2;k++){
    auto &c=stats[k];c.finish();
    std::cout<<"mode="<<names[mode]<<" policy="<<placement<<" kernel="<<k<<" measured="<<(stream.n-W)<<" local="<<stream.roi[k]<<" ";
    c.print();
    std::cout<<"instructions="<<stream.n<<" taken="<<stream.plain<<" discontinuities="<<stream.gap<<" taken_implicit="<<stream.implied<<" marked_no_ip="<<stream.nobr<<" ip_unmarked="<<stream.omit<<" nt_gaps="<<stream.bad_nt<<" switches="<<stream.transition<<" repeat_nontaken="<<stream.repeats;
    std::cout<<" entry_n="<<stream.special_n<<" entry_n856="<<stream.special_n856<<" entry_ct="<<stream.special_count<<" entry_ct856="<<stream.special_count856<<" max_run856="<<stream.contiguous856<<" common_count="<<stream.common_count<<" common_sig=0x"<<std::hex<<stream.common_sig<<std::dec;
    const char* tags[]={"jmp","ijmp","cond","call","icall","ret","other","none"};
    for(int i=0;i<8;i++)std::cout<<" "<<tags[i]<<"="<<stream.hist[i];
    std::cout<<"\n";
  }
}
int main(int argc,char **argv){
 assert(argc==3);
 Stream stream(argv[1],std::atoi(argv[2]));
 for(auto mode:{Normal,User,Direct,Observed,Low,UserDirect,Kernel,Cap512,ExcludeEntry}){
   auto r=requests(stream,mode);
   for(int p=0;p<3;p++)if(mode==Normal||mode==Cap512||p==2)simulate(stream,r,mode,p);
 }
}
