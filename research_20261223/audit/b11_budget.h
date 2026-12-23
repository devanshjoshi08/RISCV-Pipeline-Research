// Included inside b11 namespace. Handles only the capacity intervention.
namespace budget {
constexpr std::array<int,13> active{2,6,9,11,13,15,17,19,21,24,26,28,32};
struct Entry {
 U identity=0; // for measuring aliasing only
 int tag=-1;
 unsigned size[2]{},next[2]{};
 using Signature=std::array<uint8_t,active.size()>;
 Signature signatures[2][4]{};
};
struct Bucket{Entry ways[2]{};unsigned evict=0;};
inline std::array<Bucket,64> table{};
inline Entry *selected=nullptr;
inline Entry::Signature sample{};
inline U mask=0,collision=0,hits=0,evictions=0,concurrent=0,most=0,peak=0,queued=0,earlier=0;
inline U cycle=0,width=0,imperfect=0,missed=0,distinct=0,same_set=0,same_pc=0;
inline std::array<U,64> accessed{},at_pc{};
inline U pc_key(U pc) {
 pc^=pc>>30; pc*=0xbf58476d1ce4e5b9ULL;
 pc^=pc>>27; pc*=0x94d049bb133111ebULL;
 return pc^(pc>>31);
}
inline void observe(){
  mask=0;
  const auto &q=*current;
  if(mode==Plain)return;
  const auto key=pc_key(q.pc);
  auto set=key&63u;
  if(measure){
    if(cycle>q.when)std::abort();
    if(cycle!=q.when){width=0;cycle=q.when;distinct++;}
    concurrent+=width!=0;
    if(++width>most)most=width;
    if(accessed[set]==cycle){same_set++;same_pc+=at_pc[set]==q.pc;}
    accessed[set]=cycle;at_pc[set]=q.pc;
    earlier+=queued>1;
  }
  auto &b=table[set]; int tag=(key>>8)&1023u;
  unsigned way=b.evict;
  bool found=false;
  for(unsigned i=0;i<2;++i) if(b.ways[i].tag==tag){way=i;found=true;}
  selected=&b.ways[way];b.evict=1-way;
  if(found){
     if(measure){hits++;collision+=selected->identity!=q.pc;}
  }else{
     if(measure)evictions+=selected->tag>=0;
     *selected=Entry{};selected->tag=tag;selected->identity=q.pc;
  }
  for(unsigned j=0;j<active.size();j++){
     const unsigned bits=j?5:7;
     auto v=q.v[active[j]];
     unsigned folded=0;
     while(v){folded^=v&((1u<<bits)-1u);v>>=bits;}
     sample[j]=folded;
  }
  unsigned y=!outcome;
  for(unsigned k=0;k<selected->size[y];k++){
     const auto &reference=selected->signatures[y][k];
     bool prev=true;
     for(unsigned j=0;j<active.size();++j){
       bool matched=reference[j]==sample[j];
       if(prev&&matched){
          unsigned i=active[j];mask|=U(1)<<i;
          if(i%2)mask|=U(1)<<(i+1);
       }
       prev=matched;
     }
  }
}
inline void insert(){
 if(!queued)std::abort();
 queued--;
 if(!selected)return;
 const unsigned y=outcome;
 auto &p=selected->next[y];
 selected->signatures[y][p]=sample;
 p=(p+1)%4;
 if(selected->size[y]<4)selected->size[y]++;
 selected=nullptr;
}
inline bool matches(unsigned i,bool exact){
 const bool compact=(mask>>i)&1;
 if(mode==Plain)return exact;
 if(measure){imperfect+=compact&&!exact;missed+=!compact&&exact;}
 return compact;
}
inline void report(){
 std::printf("\nBUDGET");
 for(auto v:{hits,collision,evictions,concurrent,most,peak,earlier,distinct,same_set,same_pc,imperfect,missed})std::printf(" %llu",(unsigned long long)v);
 std::puts("");
}
}
