#pragma once
#include "champ.hh"
#include <zstd.h>
#include <cstddef>
#include <stdexcept>
using B = uint8_t;
struct V2 {
    Inst r;
    U wpa[2],rpa[4];
    B rs[4],ws[2],priv,cat,kind,features,id,reserved[5];
    B rv[4][64],wv[2][64];
    U value(int index=0) const {
        U x=0;assert(rs[index]<=8);memcpy(&x,rv[index],rs[index]);return x;
    }
    bool scalar() const {
        return !r.br && !r.wr[0] && r.rd[0] && !r.rd[1] && rs[0] && rs[0]<=8 && (rs[0]&(rs[0]-1))==0 && r.dst[0] && r.dst[0]!=25 && r.dst[0]!=26 && !r.dst[1] && cat==0;
    }
};
static_assert(sizeof(V2)==512 && offsetof(V2,rs)==112 && offsetof(V2,kind)==120 && offsetof(V2,rv)==128);
template<typename F>
int iterate26(const char*file,int limit,F consume){
    std::ifstream f(file,std::ios::binary|std::ios::ate); assert(f);
    size_t bytes=f.tellg();
    std::vector<B> compressed(bytes);
    f.seekg(0); f.read((char*)compressed.data(),bytes);assert(f);
    ZSTD_DStream *stream=ZSTD_createDStream(); assert(stream);
    auto rc=ZSTD_initDStream(stream);assert(!ZSTD_isError(rc));
    ZSTD_inBuffer in{compressed.data(),compressed.size(),0};
    std::vector<V2> block(2048);
    int n=0;
    while(n<limit){
        ZSTD_outBuffer out{block.data(),block.size()*sizeof(V2),0};
        rc=ZSTD_decompressStream(stream,&out,&in);
        if(ZSTD_isError(rc)) throw std::runtime_error(ZSTD_getErrorName(rc));
        if(!out.pos && in.pos==in.size) break;
        if(in.pos!=in.size && out.pos%sizeof(V2))throw std::runtime_error("record fractured mid-stream");
        int k=std::min(int(out.pos/sizeof(V2)),limit-n);
        for(int i=0;i<k;i++){
            const auto &v=block[i];
            assert(v.r.ip && v.r.br<=1 && v.r.tk<=1 && (v.features&1) && v.kind<=7);
            assert((v.kind==7)==!v.r.br);
            consume(v,n++);
        }
        if(out.pos%sizeof(V2))break;
    }
    ZSTD_freeDStream(stream);
    if(n<limit) throw std::runtime_error("not enough full input records");
    return n;
}
