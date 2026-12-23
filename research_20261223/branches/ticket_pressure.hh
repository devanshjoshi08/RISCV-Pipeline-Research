// Included inside namespace tickets just before capture. Shadow stores all
// fingerprint widths for passive comparison. An actual implementation uses
// only the selected width and one dirty bit, or a single global barrier.
namespace study{
constexpr unsigned widths[]={0,1,2,3,4,6,8,24};
constexpr int methods=sizeof(widths)/sizeof(widths[0]);
constexpr unsigned allmask=(1u<<methods)-1;
inline unsigned combine(unsigned canonical,unsigned tag){
   unsigned v=canonical|(tag<<10);
   v=(v^(v>>12))&0xffffff;
   v=(v^(v>>6))&0xffffff;
   v=(v^(v>>3))&0xffffff;
   return v;
}
inline unsigned code(unsigned loc,unsigned tag){
   unsigned canonical=(loc%span)>>1;
   if(PSK&&(loc&1))canonical^=tag&255;
   return combine(canonical,tag);
}
struct Desc {
 u64 uid;
 bool extra=false;
 unsigned active=0;
 std::array<unsigned,NBANK> sig{};
 unsigned pos[2]={~0u,~0u};
};
inline std::deque<Desc> active;
inline Desc current{};
inline bool both=false,alloc=false;
inline unsigned long broad[methods]{},dirty[methods]{},shared[methods]{};
inline unsigned long base2=0,extra2=0,installations=0,relocated=0,owners=0;
inline void predict(u64 uid,const Saved &s){
   Desc x{uid};
   for(unsigned b=1;b<=NHIST;b++){
      unsigned phys=GGI[0][b]/span;
      assert((BANK1+b)%NBANK==phys);
      x.sig[phys]=code(GGI[0][b],GTAG[b]);
      for(unsigned j=0;j<ASSOC;j++){
          unsigned loc=GGI[j][b]+j;
          assert(x.sig[phys]==code(loc,GTAG[b]));
          if(gtable[b][loc].tag==GTAG[b]){
              if((s.bank[0]==b&&s.slot[0]==loc%span)||(s.bank[1]==b&&s.slot[1]==loc%span))continue;
              if(b<=s.bank[1])x.extra=true;
          }
      }
   }
   for(int j:{0,1})if(s.bank[j])x.pos[j]=((BANK1+s.bank[j])%NBANK)*span+s.slot[j];
   active.push_back(x);
}
inline int select(u64 uid){
   int i=0;while(i<int(active.size())&&active[i].uid!=uid)i++;
   assert(i<int(active.size()));current=active[i];active.erase(active.begin()+i);
   alloc=false;
   assert(current.uid==uid);
   both=current.pos[1]!=~0u;
   for(unsigned p:current.pos)if(p!=~0u)both&=abs(2*gtable[1][p].ctr+1)==1;
   return i;
}
inline void write(unsigned loc,unsigned tag,bool move){
    unsigned codeword=code(loc,tag);
    installations+=watch;
    relocated+=watch&&move;
    for(auto&x:active){
       if(x.pos[0]==loc||x.pos[1]==loc){
          x.active=allmask;owners+=watch;continue;
       }
       unsigned diff=codeword^x.sig[loc/span];
       for(int z=0;z<methods;z++)if(!(diff&((1u<<widths[z])-1)))x.active|=1u<<z;
    }
}
inline void end(){
   if(!watch)return;
   base2+=both;extra2+=both&&current.extra;
   for(int z=0;z<methods;z++){
      bool st=(current.active>>z)&1;
      bool full=st||(both&&current.extra)||alloc;
      broad[z]+=full;dirty[z]+=st;shared[z]+=full&&mis;
   }
}
inline void dump(){
   for(auto x:{base2,extra2,installations,relocated,owners})printf(",%lu",x);
   for(int z=0;z<methods;z++)printf(",%lu,%lu,%lu",broad[z],dirty[z],shared[z]);
}
}
