#pragma once
#include "../trace26.hh"
#include "gpr.hh"
#include <zlib.h>
#include <bit>
namespace regcheck {
using pin_alias::id;
struct Data {
    std::vector<Inst> q;
    std::vector<int> kind;
    int v2=0;
    Data(const char*file,int total){
        std::string name=file;
        if(name.ends_with("zstprefix")){
            q.resize(total);kind.resize(total);
            iterate26(file,total,[&](const V2&v,int n){
                q[n]=v.r;kind[n]=v.kind;
                assert(!n||v2==v.id*256+v.features);v2=v.id*256+v.features;
            });
        }else if(name.ends_with(".xz")||name.ends_with(".xzprefix"))q=read_records(file,total);
        else{
            q.resize(total);gzFile f=gzopen(file,"rb");assert(f);
            int n=gzread(f,q.data(),total*sizeof(Inst));gzclose(f);assert(n==total*sizeof(Inst));
        }
        for(auto&r:q)assert(r.ip&&r.br<=1&&r.tk<=1);
    }
};
inline bool full(int r){return r>=3&&r<=18;}
inline bool gpr(int r){return full(id(r).parent);}
inline int parent(int reg,int shift){
    if(full(reg))return reg;
    // Alternate maps permute low-byte, word, and dword parent assignments separately.
    // Every shift is a derangement and each distinct width has a different offset.
    auto step=[](int d){return ((d<<1)&15)^((d&8)?3:0);};
    int bits=std::popcount(id(reg).reads);
    int offset=bits==1?shift:bits==2?step(shift):step(step(shift));
    return 3+((id(reg).parent-3)^offset);
}
}
