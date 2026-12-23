// Quantify restored source and changed memory versions as idealized ceilings.
// Very optimistic immediate feedback; correctness failures are diagnostics.
#include "v2reader.h"
#include <array>
#include <cstring>
#include <iostream>
#include <unordered_map>
using namespace std;
struct LastWrite {
    int any=0;
    int b[64]{};
};
struct Input {
   int physical[4]{},symbol[4]{};
   u64 producer[4]{},values[4]{};
   int arity=0;
   bool known=true;
};
struct State {
   int n=0;
   Input in{};
   int out=0;
   u64 ea=0,value=0;
   int width=0;
};
struct Site {
   State last{},ways[4]{};
   int conf=0;
};
struct Stat {
#define VERSION_FIELDS(F) F(insn) F(ld) F(st) F(simple) F(stack) F(unstable) F(stable) F(stable_saturated) F(base_line) F(base_byte) F(base_byte_conf) F(restore) F(restore_conf) F(restore_sameproducer) F(restore_stack) F(restore_onereg) F(restore_value) F(restore_symbol) F(restore_symbol_plain) F(restore_byload) F(restore_byalu) F(restore_immutable) F(write_hidden) F(write_hidden_changed) F(write_hidden_unrenamed) F(write_visible) F(stable_multimode) F(stable_multimode_symbol) F(stable_multimode_physical) F(stable_multimode_producer) F(stable_multimode_value) F(stable_short) F(symbol_hit) F(symbol_bad) F(src_bad) F(alu_hit) F(alu_bad) F(diff_value_with_no_store) F(diff_ea_with_no_write) F(restore_ready_8) F(restore_ready_32) F(restore_ready_128) F(restore_intra_call) F(same_physical_silent) F(always_byte_match)
#define D(x) long long x=0;
    VERSION_FIELDS(D)
    static void header(){
        cout<<"trace,isa";
#define H(x) cout<<"," #x;
        VERSION_FIELDS(H)
        cout<<"\n";
    }
    void report(const string &id,const string &isa)const{
        cout<<id<<","<<isa;
#define R(x) cout<<","<<x;
        VERSION_FIELDS(R)
        cout<<endl;
    }
};
struct Reuse {
    unordered_map<u64,LastWrite> writes;
    unordered_map<u64,Site> bypc;
    Stat warm,total;
    int physical[256]{},symbol[256]{},lastkind[256]{},lastn[256]{},lastcall=0;
    u64 prod[256]{},values[256]{};
    bool known[256]{};
    bool arm;
    int skip;
    explicit Reuse(bool isa,int warm):arm(isa),skip(warm){
       for(int i=0;i<256;i++)physical[i]=symbol[i]=i+1;
       if(arm)known[65]=true;
    }
    void store(int n,u64 ea,int width) {
       while(width) {
          auto &x=writes[ea>>6];x.any=n;
          int off=int(ea&63),len=min(width,64-off);
          for(int j=off;j<off+len;j++)x.b[j]=n;
          ea+=len;width-=len;
       }
    }
    pair<int,int> written(u64 ea,int width) const {
       int line=0,byte=0;
       while(width) {
          auto it=writes.find(ea>>6);
          int off=int(ea&63),len=min(width,64-off);
          if(it!=writes.end()){
             auto &x=it->second;line=max(line,x.any);
             for(int j=off;j<off+len;j++)byte=max(byte,x.b[j]);
          }
          ea+=len;width-=len;
       }
       return {line,byte};
    }
    void step(int n,u64 pc,bool load,bool st,bool simple,bool alu,bool call,
              u64 ea,int width,u64 value,const u8* src,int ni,const u8* dst,int no,
              const u64* regvalues,u64 sea,int swidth) {
       auto &s=n<=skip?warm:total;
       s.insn++;s.ld+=load;s.st+=st;
       if(call)lastcall=n;
       int sym=n*8+512;
       if(simple||alu) {
          auto& site=bypc[pc];auto& l=site.last;
          Input in{};bool stack=false,modified_by_load=false,modified_by_alu=false;
          int newest=0;
          for(int j=0;j<ni;j++) {
             int r=src[j];
             if(!arm && (!r || r==26))continue;
             if(arm && r==65)continue;
             int idx=in.arity++;require(idx<4,"more than four inputs");
             in.physical[idx]=physical[r];in.symbol[idx]=symbol[r];
             in.values[idx]=values[r];in.producer[idx]=prod[r];
             in.known&=known[r];stack|=r==(arm?31:6);
             newest=max(newest,lastn[r]);
             if(physical[r]!=l.in.physical[idx]) {
                 modified_by_load|=lastkind[r]==1;
                 modified_by_alu|=lastkind[r]==2;
             }
          }
          bool physical_eq=l.n && !memcmp(in.physical,l.in.physical,sizeof(in.physical));
          bool symbolic=l.n && !memcmp(in.symbol,l.in.symbol,sizeof(in.symbol));
          bool same_producer=l.n && !memcmp(in.producer,l.in.producer,sizeof(in.producer));
          bool equal_val=in.known && l.in.known && !memcmp(in.values,l.in.values,sizeof(in.values));
          State now{n,in,sym,ea,value,width};
          if(simple) {
             s.simple++;s.stack+=stack;
             auto [line,byte]=written(ea,width);
             bool same=l.n && l.ea==ea && l.width==width;
             bool sameval=same && l.value==value;
             bool hot=site.conf>=30;
             bool unwritten=same && byte<=l.n;
             bool clean=unwritten && sameval;
             bool restored=clean && !physical_eq;
             s.unstable+=!same;s.stable+=same;s.stable_saturated+=sameval && hot;
             s.base_line+=clean && line<=l.n && physical_eq;
             s.base_byte+=clean && physical_eq;s.base_byte_conf+=clean && physical_eq && hot;
             s.restore+=restored;s.restore_conf+=restored&&hot;s.restore_sameproducer+=restored&&same_producer;
             s.restore_stack+=restored&&stack;s.restore_onereg+=restored&&in.arity==1;
             s.restore_value+=restored&&equal_val;s.restore_symbol+=restored&&symbolic;
             s.restore_symbol_plain+=restored&&symbolic&&!stack;
             s.restore_byload+=restored&&modified_by_load;s.restore_byalu+=restored&&modified_by_alu;
             s.restore_immutable+=restored&&!byte;
             s.restore_ready_8+=restored&&n-newest>=8;s.restore_ready_32+=restored&&n-newest>=32;
             s.restore_ready_128+=restored&&n-newest>=128;s.restore_intra_call+=restored&&l.n>=lastcall;
             s.write_hidden+=same && !unwritten;s.write_hidden_changed+=same && !unwritten && !sameval;
             s.write_hidden_unrenamed+=same && !unwritten && physical_eq;
             s.same_physical_silent+=sameval && !unwritten && physical_eq;
             s.write_visible+=same && !unwritten && byte>n-96;
             s.stable_short+=clean && n-l.n<=64;
             s.diff_value_with_no_store+=unwritten&&!sameval;
             s.diff_ea_with_no_write+=physical_eq&&!same;
             s.src_bad+=arm && l.n && equal_val && !same;
             auto [oldline,oldbyte]=written(l.ea,l.width);(void)oldline;
             if(symbolic && l.n>=oldbyte) {
                s.symbol_hit++;s.symbol_bad+=!sameval;
                if(sameval)now.out=l.out;
             }
             int pos=3;
             for(int j=0;j<4;j++){
                 auto& e=site.ways[j];
                 if(e.n && e.ea==ea && e.width==width) {
                    pos=j;
                    if(!same && byte<=e.n && e.value==value) {
                       s.stable_multimode++;
                       s.stable_multimode_symbol+=!memcmp(in.symbol,e.in.symbol,sizeof(in.symbol));
                       s.stable_multimode_physical+=!memcmp(in.physical,e.in.physical,sizeof(in.physical));
                       s.stable_multimode_producer+=!memcmp(in.producer,e.in.producer,sizeof(in.producer));
                       s.stable_multimode_value+=in.known && e.in.known && !memcmp(in.values,e.in.values,sizeof(in.values));
                    }
                    break;
                 }
             }
             for(int j=pos;j>0;j--)site.ways[j]=site.ways[j-1];
             site.ways[0]=now;
             site.conf=sameval?min(31,site.conf+1):site.conf/2;
             s.always_byte_match+=clean;
          } else if(alu && symbolic) {
             s.alu_hit++;
             bool bad=arm && value!=l.value;
             s.alu_bad+=bad;
             if(!bad)now.out=l.out;
          }
          l=now;
          sym=now.out;
       }
       if(st)store(n,sea,swidth);
       for(int j=0;j<no;j++) {
          int r=dst[j];
          if((arm && r==65)||(!arm && (!r||r==26)))continue;
          physical[r]=n*8+j+512;symbol[r]=j?physical[r]:sym;prod[r]=pc;
          lastkind[r]=load?1:alu?2:3;lastn[r]=n;
          if(arm){values[r]=regvalues[j];known[r]=r<32||r==64;}
       }
    }
    void cbp(int n,const Inst&a) {
        bool simple=a.scalar() && !a.upd;
        bool alu=a.type==0 && a.nout==1 && a.dst[0]<32 && a.nin<=4;
        for(int j=0;j<a.nin;++j)if(a.src[j]>=32 && a.src[j]<64)alu=false;
        step(n,a.pc,a.load(),a.store(),simple,alu,a.type==9||a.type==10,a.ea,a.size,a.value[0],a.src,a.nin,a.dst,a.nout,a.value,a.ea,a.size);
    }
    void v2(int n,const V2&a) {
        bool load=a.ld[0],store=a.sto[0];
        bool reg=a.dst[0] && a.dst[0]<25 && a.dst[0]!=6 && !a.dst[1];
        bool simple=load&&!store&&!a.br&&reg&&a.lsize[0]<=8;
        bool alu=!load&&!store&&!a.br&&reg&&a.type==0;
        u64 value;memcpy(&value,a.lval[0],8);value&=mask(a.lsize[0]);
        step(n,a.pc,load,store,simple,alu,a.br && (a.branch_type==3||a.branch_type==4),
             a.ld[0],a.lsize[0],value,a.src,4,a.dst,2,nullptr,a.sto[0],a.ssize[0]);
    }
};
int main(int argc,char** argv)try {
    require(argc>=4,"v2versions SKIP END id=trace ...");
    Stat::header();int skip=stoi(argv[1]),end=stoi(argv[2]);
    for(int i=3;i<argc;i++){
        string arg=argv[i];size_t pos=arg.find('=');string f=arg.substr(pos+1);
        bool arm=f.ends_with(".gz");
        Reuse r(arm,skip);
        if(arm){
           Reader reader(f);Inst a;
           for(int j=1;j<=end;j++){require(reader.next(a),"short CBP");r.cbp(j,a);}
        } else {
           V2Reader reader(f);int n=reader.scan(end,[&](int j,const V2&a){r.v2(j,a);});
           require(n==end,"short v2");
        }
        r.total.report(arg.substr(0,pos),arm?"arm":"x86");
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
