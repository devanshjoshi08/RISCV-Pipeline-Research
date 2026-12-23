#pragma once
// Read CBP2025 compressed AArch64 instruction records. See /tmp/.../cbp/lib/trace_reader.h.
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <stdexcept>
#include <string>
#include <zlib.h>
using U=uint64_t;
using B=uint8_t;
constexpr int Regs=66;
struct Val { U lo,hi; bool operator==(const Val& o)const{return lo==o.lo&&hi==o.hi;} };
struct Rec {
    U pc,ea,target; B kind,nin,nout,taken,size,upd,offset;
    B in[Regs],out[Regs];
    Val v[Regs];
    bool scalarload()const{ return kind==1 && !upd && nout==1 && out[0]<31 && (size==1||size==2||size==4||size==8); }
    bool alu()const{return kind==0 || kind==7;}
    bool br()const{return (kind>=3&&kind<=5)||kind>=9;}
};
struct Source {
    gzFile f;
    explicit Source(const char* name):f(gzopen(name,"rb")){
        if(!f||gzbuffer(f,1<<18)) throw std::runtime_error("open trace failed");
    }
    ~Source(){gzclose(f);}
    void bytes(void* d,int n){ if(n && gzread(f,d,n)!=n)throw std::runtime_error("short record"); }
    B byte(){ B b; bytes(&b,1); return b; }
    U word(){ U w; bytes(&w,8); return w; }
    bool read(Rec& r){
        int n=gzread(f,&r.pc,8);
        if(!n&&gzeof(f))return false;
        if(n!=8)throw std::runtime_error("partial PC");
        r.kind=byte(); assert(r.kind<=11 && r.kind!=8);
        r.ea=0;r.target=r.pc+4;r.taken=r.size=r.upd=r.offset=0;
        if(r.kind==1||r.kind==2){r.ea=word();r.size=byte();r.upd=byte();if(r.kind==2)r.offset=byte();assert(r.upd<=1&&r.offset<=1);}
        if(r.br()){r.taken=byte();assert(r.taken<=1);if(r.taken)r.target=word();}
        r.nin=byte();assert(r.nin<=Regs);bytes(r.in,r.nin);
        for(int i=0;i<r.nin;i++)assert(r.in[i]<Regs);
        r.nout=byte(); assert(r.nout<=Regs);bytes(r.out,r.nout);
        for(int i=0;i<r.nout;i++){
            int t=r.out[i];assert(t<Regs);
            r.v[i].lo=word(); r.v[i].hi=t>=32&&t<64?word():0;
        }
        return true;
    }
};
