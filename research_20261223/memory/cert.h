#pragma once
// Stable-load ceiling screen. No timing or safety claims.
// Age ordered training, idealized store timing and immutable PC/ISA.
#include "v2reader.h"
#include <array>
#include <iostream>
#include <unordered_map>
using namespace std;
struct LastWrite {
   int byte[64]{},line=0;
};
struct Inputs {
   int n=0,producer[4]{};
   int r=0;
   u64 source_pc=0,source_value=0;
   bool sp=false,known=false,load=false,alu=false;
};
struct Access {
   int n=0;
   u64 pc=0,ea=0,value=0;
   int width=0;
   Inputs in;
   bool qualifies=false;
};
struct Entry {
  Access a;
  int conf=0,used=0;
};
struct Watch {
  int used=0;u64 key=0;
};
template<class T,int sets,int ways=4> struct Table {
    T data[sets][ways]{};
    T* find(u64 key,int n,bool alloc) {
        auto& s=data[mix(key)%sets];
        auto* victim=&s[0];
        for(auto& x:s) {
            u64 tag;
            if constexpr (is_same_v<T,Entry>)tag=x.a.pc;
            else tag=x.key;
            if(x.used && tag==key){x.used=n;return &x;}
            if(x.used<victim->used)victim=&x;
        }
        if(!alloc)return nullptr;
        *victim={};victim->used=n;
        if constexpr (is_same_v<T,Watch>)victim->key=key;
        return victim;
    }
};
enum Decision { None, BaseHit, BaseMiss, PcHit, PcMiss };
struct CertStat {
#define FIELDS(F) F(insn) F(ld) F(simple) F(hot) F(evicted) F(dirty) F(base) F(basebad) F(rewrite) F(any_correct) F(one) F(one_correct) F(pc) F(pc_correct) F(pc_conflict) F(pc_unknown) F(pc_operand_eq) F(pc_addr_bad) F(pc_data_bad) F(pc_sp) F(pc_plain8) F(pc_fromload) F(pc_fromalu) F(pc_ready_8) F(pc_ready_32) F(pc_ready_128) F(pc_old_64) F(pc_old_256) F(pc_no_store_64) F(pc_multi) F(pc_oracle_zero) F(pc_diffsrc) F(pc_same_val_diff_ea) F(pc_late_compare)
#define D(x) long long x=0;
    FIELDS(D)
    static void header(){
        cout<<"trace,isa,delay,bytes,threshold";
#define H(x) cout<<"," #x;
        FIELDS(H)
        cout<<"\n";
    }
    void report(const string &id,bool arm,int delay,bool bytes,int threshold)const{
        cout<<id<<","<<(arm?"arm":"x86")<<","<<delay<<","<<bytes<<","<<threshold;
#define R(x) cout<<","<<x;
        FIELDS(R)
        cout<<endl;
    }
};
struct Engine {
    Table<Entry,128> sld;
    Table<Watch,32> amt;
    unordered_map<u64,LastWrite> written;
    CertStat warm,total;
    int physical[256]{},kind[256]{},last_store=0,last_hit[256]{};
    u64 prod[256]{},values[256]{};
    bool known[256]{};
    bool arm;
    int skip,delay;
    bool bytes;
    int threshold;
    Access queue[256]{};
    explicit Engine(bool isa,int warm,int d,bool b,int t):arm(isa),skip(warm),delay(d),bytes(b),threshold(t){
        require(d>=0 && d<256,"delay");
        for(int i=0;i<256;i++)physical[i]=-1-i;
    }
    void store(int n,u64 ea,int width){
       last_store=n;
       while(width){
           auto& x=written[ea>>6];x.line=n;
           int off=int(ea&63),len=min(width,64-off);
           for(int j=off;j<off+len;j++)x.byte[j]=n;
           ea+=len;width-=len;
       }
    }
    bool changed(const Access&a) const {
       auto it=written.find(a.ea>>6);
       if(it==written.end())return false;
       auto& x=it->second;if(!bytes)return x.line>a.n;
       for(int j=0;j<a.width;j++)if(x.byte[(a.ea&63)+j]>a.n)return true;
       return false;
    }
    void train(int n,const Access&a){
        if(!a.qualifies)return;
        auto& s=*sld.find(a.pc,n,true);
        bool hit=s.a.n && s.a.ea==a.ea && s.a.width==a.width && s.a.value==a.value;
        s.conf=hit?min(31,s.conf+1):s.conf/2;
        s.a=a;
        if(s.conf>=threshold)amt.find(a.ea>>6,n,true);
    }
    Decision outcome=None;
    void predict(int n,const Access&a,CertStat&s) {
        s.simple++;
        auto* slot=sld.find(a.pc,n,false);
        if(!slot||!slot->a.n||slot->conf<threshold)return;
        const auto& l=slot->a;s.hot++;
        if(!amt.find(l.ea>>6,n,false)){s.evicted++;return;}
        if(changed(l)){s.dirty++;return;}
        bool addr=a.ea==l.ea&&a.width==l.width;
        bool hit=addr && a.value==l.value;
        bool same=l.in.n==a.in.n && !memcmp(l.in.producer,a.in.producer,sizeof(a.in.producer));
        if(same) {outcome=hit?BaseHit:BaseMiss;s.base++;s.basebad+=!hit;return;}
        s.rewrite++;s.any_correct+=hit;
        if(l.in.n!=1 || a.in.n!=1)return;
        s.one++;s.one_correct+=hit;
        if(l.in.source_pc!=a.in.source_pc||!a.in.source_pc)return;
        outcome=hit?PcHit:PcMiss;s.pc++;s.pc_correct+=hit;
        int d=n-a.in.producer[0];
        bool known=a.in.known && l.in.known;
        bool equal=known && a.in.source_value==l.in.source_value;
        s.pc_unknown+=!known;s.pc_operand_eq+=equal;
        s.pc_addr_bad+=!addr;s.pc_data_bad+=addr && !hit;
        s.pc_diffsrc+=known && !equal && addr;
        s.pc_same_val_diff_ea+=equal&&!addr;
        if(hit) {
            s.pc_conflict+=written[l.ea>>6].line>l.n;
            s.pc_sp+=a.in.sp;
            s.pc_plain8+=!a.in.sp&&a.width==8&&a.ea%8==0;
            s.pc_fromload+=a.in.load;s.pc_fromalu+=a.in.alu;
            s.pc_ready_8+=d>=8;s.pc_ready_32+=d>=32;s.pc_ready_128+=d>=128;
            s.pc_old_64+=n-l.n>=64;s.pc_old_256+=n-l.n>=256;
            s.pc_no_store_64+=last_store<=max(n-64,l.n);
            s.pc_oracle_zero+=a.value==0;
            s.pc_late_compare+=d<8;
        }
    }
    void step(int n,u64 pc,bool load,bool st,bool simple,bool alu,
              u64 ea,int width,u64 value,const u8* src,int ni,const u8* dst,int no,
              const u64* regvalues,u64 sea,int swidth) {
       outcome=None;
       auto& s=n<=skip?warm:total;
       s.insn++;s.ld+=load;
       if(delay && n>delay)train(n,queue[(n-delay)&255]);
       Access a{};
       if(simple && width>=1 && (ea&63)+width<=64) {
          a={n,pc,ea,value,width,{},true};
          auto& x=a.in;
          for(int j=0;j<ni;j++) {
             int r=src[j];
             if(!arm && (!r || r==26))continue;
             if(arm && r==65)continue;
             require(x.n<4,"more than four inputs");
             x.producer[x.n++]=physical[r];
             x.r=r;x.source_pc=prod[r];x.source_value=values[r];
             x.known=known[r];x.sp|=r==(arm?31:6);
             x.load=kind[r]==1;x.alu=kind[r]==2;
          }
          auto hits=s.pc_correct;
          predict(n,a,s);
          if(s.pc_correct!=hits) {
              int r=a.in.r;
              if(last_hit[r]==physical[r])s.pc_multi++;
              last_hit[r]=physical[r];
          }
       }
       if(delay)queue[n&255]=a;
       else train(n,a);
       if(st)store(n,sea,swidth);
       for(int j=0;j<no;j++) {
          int r=dst[j];
          if((arm && r==65)||(!arm && (!r||r==26)))continue;
          physical[r]=n;prod[r]=pc;
          kind[r]=load?1:alu?2:3;
          if(arm){values[r]=regvalues[j];known[r]=r<32||r==64;}
       }
    }
    void cbp(int n,const Inst&a) {
        bool simple=a.scalar() && !a.upd;
        bool alu=a.type==0;
        step(n,a.pc,a.load(),a.store(),simple,alu,a.ea,a.size,a.value[0],a.src,a.nin,a.dst,a.nout,a.value,a.ea,a.size);
    }
    void v2(int n,const V2&a) {
        bool load=a.ld[0],store=a.sto[0];
        bool reg=a.dst[0] && a.dst[0]<25 && a.dst[0]!=6 && !a.dst[1];
        bool simple=load&&!store&&!a.br&&reg&&a.lsize[0]<=8;
        bool alu=!load&&!store&&!a.br&&a.type==0;
        u64 value;memcpy(&value,a.lval[0],8);value&=mask(a.lsize[0]);
        step(n,a.pc,load,store,simple,alu,a.ld[0],a.lsize[0],value,a.src,4,a.dst,2,nullptr,a.sto[0],a.ssize[0]);
    }
};
