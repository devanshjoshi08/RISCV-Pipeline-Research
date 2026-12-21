#include "Vbench.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#define CHECK(expr) do{if(!(expr)){fprintf(stderr,"CHECK %s:%d %s\n",__FILE__,__LINE__,#expr);abort();}}while(0)

constexpr int warm=512, tail=1024;
constexpr unsigned pc=0x40000058;
struct Counts {
  int n=0,errors=0,allocs=0,eq[3]={},older[3]={},uses[6]={},wrong[6]={};
  int focus=0,hit=0,selected=0,longer=0,other=0;
  void emit(int gap,int w,int m,int mode,int period) const {
    printf("%d,%d,%d,%d,%d,%d,%d,%d",gap,w,m,mode,period,n,errors,allocs);
    for(auto a:{eq,older}) for(int j=0;j<3;j++) printf(",%d",a[j]);
    for(auto a:{uses,wrong}) for(int j=0;j<6;j++) printf(",%d",a[j]);
    printf(",%d,%d,%d,%d,%d\n",focus,hit,selected,longer,other);
  }
};
struct Replay {
  Vbench t;
  int bank, w, gap, mode;
  uint64_t h=0;
  Replay(int width,int spacing,int variant): bank(width==4?1:width==8?2:3),w(width),gap(spacing),mode(variant) {
    t.pc=pc; t.mode=mode;
    t.hist=t.clk=t.read_en=t.train_en=t.id_in=t.y=t.alt_in=t.pred_in=0;
    t.rst=1; tick(); t.rst=0;
    for(int i=0;i<4096;i++) tick();
  }
  ~Replay(){t.final();}
  void tick(){t.clk=0;t.eval();t.clk=1;t.eval();}
  void branch(unsigned y,Counts& c){
    t.hist=h; t.read_en=1; tick(); t.read_en=0;
    CHECK(t.id<6 && (t.hit>>t.id)==1 && (t.hit&1) && ((t.vote>>t.id)&1)==t.pred);
    if(!mode) CHECK(t.same);
    unsigned id=t.id;
    bool miss=(t.pred!=y);
    t.pred_in=t.pred; t.alt_in=t.alt; t.id_in=id; t.y=y; t.train_en=1;
    t.clk=0;t.eval();
    if(!mode) CHECK(t.same);
    CHECK(t.alloc==0 || (miss && (t.alloc>>(id+1))!=0 && (t.alloc&(t.alloc-1))==0));
    c.n++; c.uses[id]++; c.errors+=miss; c.wrong[id]+=miss; c.allocs+=t.alloc!=0;
    for(int i=0;i<5;i++){
      int k=4<<i;
      unsigned row=(pc^(pc>>8)^(pc>>16))&255, tag=pc&511;
      for(int j=0;j<k;j++){
        row^=((h>>j)&1)<<(j%8);
        tag^=(((h>>j)^(h>>((j+1)%k)))&1)<<(j%9);
      }
      if(i<3){
        bool eq=((h^(h>>k))&((1u<<k)-1))==0, older=(h>>k)&1;
        c.eq[i]+=eq; c.older[i]+=older;
        bool b=(mode==1?eq:mode==2?older:false);
        if(b){row^=128;tag^=256;}
      }
      CHECK(t.read_key[i]==(tag*256+row) && t.train_key[i]==t.read_key[i]);
    }
    if((h&((1ULL<<(2*w))-1))==0){
      c.focus++;
      c.hit+=(t.hit>>bank)&1;
      c.selected+=id==unsigned(bank);
      c.longer+=id>unsigned(bank);
    } else c.other+=miss;
    t.clk=1;t.eval();
    t.train_en=0;
    for(int i=2;i<gap;i++) tick();
    h=h*2+y;
  }
  void run(int m){
    Counts c{};
    auto block=[&](int n){for(int j=0;j<n;j++)branch(0,c);branch(1,c);};
    block(0);block(2*w);
    c.emit(gap,w,m,mode,-1);
    for(int p=0;p<warm+tail;p++){
      c={};
      for(int j=0;j<m;j++)block(2*w+1);
      block(2*w);block(2*w);block(2*w+2);
      c.emit(gap,w,m,mode,p);
    }
    fflush(stdout);
  }
};
int main(int argc,char**argv){
  Verilated::commandArgs(argc,argv);
  Verilated::threadContextp()->threads(1);
  Verilated::randReset(0);
  puts("gap,w,m,mode,period,n,errors,allocs,eq4,eq8,eq16,old4,old8,old16,base,w4,w8,w16,w32,w64,err_base,err4,err8,err16,err32,err64,zero2w,hits_at_zero2w,selected_at_zero2w,longer_at_zero2w,errors_elsewhere");
  for(int gap:{4,5}) for(int w:{4,8,16}) for(int m:{0,1,4,16}) for(int mode:{0,1,2})
    Replay(w,gap,mode).run(m);
}
