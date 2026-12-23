#include "macro.h"
// AArch64-shaped CBP control case. Keep source names explicit, including
// flags. Values and observed EAs are deliberately excluded from the test.
struct Inst{
 u64 pc;
 u8 op,ns,nd,src[8],dst[8];
 bool taken;
 bool ctrl()const{return op==3||op==4||op==5||op>=9;}
};
using Mask=__uint128_t;
Mask named(const u8*p,int n){
 Mask v=0;
 for(int i=0;i<n;i++){assert(p[i]<128);v|=Mask(1)<<p[i];}
 return v;
}
int pop(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Raw{u64 pc;unsigned fetch,execute,macro,flags;};
static_assert(sizeof(Raw)==24);
struct Seen{int nt=-1,t=-1;u64 target=0;bool unstable=false;};
struct Board {
 long n=0,forward=0,stationary=0,prior=0,arm=0,reach=0,alive=0,clean=0,noload=0;
 long zero=0,single=0,flat=0,none=0,sloppy=0,live0=0,noctrl=0,tiny=0;
 long sumgap=0,sumwin=0,vec=0,noname=0,nohazard=0;
 void print(){
    for(auto x:{n,forward,stationary,prior,arm,reach,alive,clean,noload,zero,single,flat,none,sloppy,live0,noctrl,tiny,sumgap,sumwin,vec,noname,nohazard})
      printf(",%ld",x);
 }
};
constexpr int lens[]={0,4,8,16,32,64,128,-4,-8,-12};
constexpr int NL=sizeof(lens)/sizeof(lens[0]);
struct Site{long n=0,arm=0,alive=0,clean=0,zero=0;};
using Key=pair<u64,bool>;
int main(int argc,char**argv){
 assert(argc==5);
 vector<Inst> v;v.reserve(2400000);
 {
   Input in(argv[1],0,2400000);
   while(in.pos<in.bytes.size()){
       Inst e{};e.pc=in.read<u64>();e.op=in.read<u8>();
       assert(e.op<12&&e.op!=8);
       if(e.op==1||e.op==2)in.pos+=10+(e.op==2);
       if(e.ctrl()){
          e.taken=in.read<u8>();if(e.taken)in.pos+=8;
       }
       e.ns=in.read<u8>();assert(e.ns<=8);for(int j=0;j<e.ns;j++)e.src[j]=in.read<u8>();
       e.nd=in.read<u8>();assert(e.nd<=8);for(int j=0;j<e.nd;j++)e.dst[j]=in.read<u8>();
       for(int j=0;j<e.nd;j++)in.pos+=e.dst[j]>=32&&e.dst[j]<64?16:8;
       assert(in.pos<=in.bytes.size());v.push_back(e);
   }
 }
 int N=v.size();assert(N==2400000);
 unordered_map<u64,Seen> past;
 map<Key,Site> sites;Board rows[2][NL]{};
 ifstream input(argv[2],ios::binary);Raw r{};
 for(int i=0;i<N;i++){
    if(i>=128){
       int j=i-128;auto&b=v[j];
       if(b.op==3){
          auto&entry=past[b.pc];
          if(!b.taken)entry.nt=j;
          else{
             if(entry.t>=0&&entry.target!=v[j+1].pc)entry.unstable=true;
             entry.t=j;entry.target=v[j+1].pc;
          }
       }
    }
    auto&e=v[i];if(e.op!=3)continue;assert(input.read((char*)&r,sizeof(r)));
    assert(e.pc==r.pc&&r.macro==i+1&&(r.flags&1)==e.taken&&r.fetch<=r.execute);
    if(i<400000||!((r.flags^(r.flags>>1))&1))continue;
    bool y=e.taken;auto&old=past[e.pc];auto&site=sites[{e.pc,y}];site.n++;
    Board *row=rows[y];auto incr=[&](long Board::*key){for(int j=0;j<NL;j++)row[j].*key+=1;};
    incr(&Board::n);if(i+1==N)continue;
    u64 target=y?v[i+1].pc:old.target;
    if(target<=e.pc+4||target>e.pc+4*33||(target-e.pc)%4)continue;
    incr(&Board::forward);
    if(old.unstable||old.t<0||old.target!=target)continue;
    incr(&Board::stationary);
    int a=y?old.nt:i;if(a<0)continue;
    incr(&Board::prior);
    int gap=(target-e.pc)/4-1,join=y?i+1:i+1+gap;
    if(join>=N||v[join].pc!=target||v[a+gap+1].pc!=target)continue;
    bool valid=true,store=false,load=false,invisible=false;Mask poison=0;
    for(int j=1;j<=gap;j++){
       auto&m=v[a+j];
       if(m.pc!=e.pc+4*j||m.ctrl()){valid=false;break;}
       store|=m.op==2;load|=m.op==1;
       invisible|=!m.nd&&m.op!=2;
       poison|=named(m.dst,m.nd);
    }
    if(!valid)continue;
    incr(&Board::arm);site.arm++;
    for(int j=0;j<NL;j++){
       auto&z=row[j];int w=lens[j];bool focus=w==-8;
       if(w<0){
          // Optimistic 6 instructions/step after fixed fetch-to-rename
          // delay. A correct-path flush cannot reveal wrong-path timing.
          int h=min(128-gap,(int(r.execute-r.fetch)+w)*6-gap);
          if(h<4)continue;
          w=h;
       }
       if(join+w>N)continue;
       z.reach++;z.sumgap+=gap;z.sumwin+=w;
       z.noname+=invisible;z.vec+=bool((poison>>32)&0xffffffffu);
       z.none+=!poison;
       bool use=false,read=false,control=false;
       Mask live=poison;
       for(int k=0;k<w;k++){
          auto&m=v[join+k];read|=m.op==1;control|=m.ctrl();
          if(named(m.src,m.ns)&live){use=true;break;}
          live&=~named(m.dst,m.nd);
       }
       z.sloppy+=!use;
       if(use)continue;
       z.alive++;site.alive+=focus;
       z.nohazard+=!store||!read;
       if(store)continue;
       z.clean++;site.clean+=focus;z.noload+=!load;
       z.zero+=!live;site.zero+=focus&&!live;
       z.single+=pop(live)<=1;z.flat+=!control;z.tiny+=gap<=4;
       z.noctrl+=!control&&!live;
       z.live0+=!live&&!load;
    }
 }
 assert(input.peek()==EOF);
 for(int y=0;y<=1;y++)for(int j=0;j<NL;j++){
   printf("%s,%d,%d",argv[3],y,lens[j]);rows[y][j].print();printf("\n");
 }
 FILE *f=fopen(argv[4],"a");assert(f);
 for(auto&[key,s]:sites)if(s.arm)fprintf(f,"%s,0x%llx,%d,%ld,%ld,%ld,%ld,%ld\n",argv[3],(unsigned long long)key.first,int(key.second),s.n,s.arm,s.alive,s.clean,s.zero);
 fclose(f);
}
