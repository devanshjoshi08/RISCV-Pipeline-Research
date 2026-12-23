#pragma once
// Dynamic provenance of actual, physical TAGE allocations. No policy changes.
// Stack of predictions and later updates can interleave. Attribution of read
// hits belongs at fetch; an owner may have been replaced by correction time.
namespace ledger {
using U=uint64_t;using I=uint32_t;
constexpr int D=14;
constexpr int slot[D]={2,6,9,11,13,15,17,19,21,24,26,28,32,36};
struct Event{
    U pc=0,placed=0;
    I n=0,flags=0,keys[D]{};
};
struct Hit{I n=0,source=0;uint8_t provider=0,original=0,kind=0,reserved=0;};
static_assert(sizeof(Event)==80&&sizeof(Hit)==12);
struct Owner{I mac=0;uint16_t tag=0;uint8_t provider=0;};
static Owner live[2][65536];
inline FILE*ev=nullptr,*hit=nullptr;
inline Event row;
inline void setup(){
    if(auto x=getenv("EVENTS")){
        ev=fopen(x,"wb");hit=fopen(getenv("HITS"),"wb");assert(ev&&hit);
    }
}
inline void fetch(I n,int provider,int ix,unsigned tag,bool taken,bool p,bool tage,bool longest,bool alt){
    if(!hit||!provider)return;
    assert(ix>=0&&ix<65536);
    auto &o=live[provider>=13][ix];
    if(!o.provider)return; // cold tag zero
    assert(tag==o.tag&&n>o.mac);
    Hit z{n,o.mac,uint8_t(provider),o.provider,uint8_t(taken|(p<<1)|(tage<<2)|(longest<<3)|(alt<<4)),0};
    assert(fwrite(&z,sizeof(z),1,hit));
}
inline void observe(U pc,I serial,bool y,bool prediction,bool tage,int provider,bool weak,const int*x,const unsigned*t,const bool*active){
    row.pc=pc;row.n=serial;row.placed=0;row.flags=y|(prediction<<1)|(tage<<2)|(weak<<3)|(provider<<8);
    for(int j=0;j<D;j++){
        int b=slot[j];assert(active[b]&&x[b]>=0&&x[b]<65536&&t[b]<65536);
        row.keys[j]=(I(x[b])<<16)|t[b];
    }
}
inline void install(int bank,int x,unsigned tag){
    row.placed|=U(1)<<bank;
    if(ev)live[bank>=13][x]={row.n,uint16_t(tag),uint8_t(bank)};
}
inline void emit(){if(ev)assert(fwrite(&row,sizeof(row),1,ev));}
inline void finish(){if(ev){assert(!fclose(ev));assert(!fclose(hit));}}
}
