#pragma once
#include <zstd.h>
#include <array>
#include <cassert>
#include <cstring>
#include <cstdint>
#include <memory>
#include <stdexcept>
#include <fstream>
#include <vector>
namespace v2 {
using Word=std::uint64_t;
using Byte=unsigned char;
struct Raw {
    Byte bytes[512];
    Word read(int off,int len=8)const{
        assert(off>=0&&off+len<=512&&len<=8);
        Word v=0;std::memcpy(&v,bytes+off,len);return v;
    }
    Word pc()const{return read(0);}
    Word address(int idx)const{assert(idx>=0&&idx<6);return read((idx<4?32:16)+8*(idx%4));}
    int size(int idx)const{assert(idx>=0&&idx<6);return bytes[112+idx];}
    Word data(int idx)const{return read(128+idx*64,size(idx));}
    unsigned char byte(int idx,int pos)const{return bytes[128+idx*64+pos];}
};
static_assert(sizeof(Raw)==512);
struct Stream {
    std::ifstream src;
    std::vector<Byte> compressed;
    std::array<Raw,1024> decoded;
    std::unique_ptr<ZSTD_DCtx,decltype(&ZSTD_freeDCtx)> d{ZSTD_createDCtx(),ZSTD_freeDCtx};
    ZSTD_inBuffer input{nullptr,0,0};size_t current=0,valid=0;
    explicit Stream(const char* p):src(p,std::ios::binary),compressed(1<<17){
        assert(src&&d);
        const Word one=1;assert(*reinterpret_cast<const Byte*>(&one)==1);
    }
    const Raw& next(){
        if(current==valid){
            ZSTD_outBuffer out{decoded.data(),sizeof(decoded),0};
            while(out.pos<out.size){
                if(input.size==input.pos){
                    src.read(reinterpret_cast<char*>(compressed.data()),compressed.size());
                    input={compressed.data(),size_t(src.gcount()),0};
                    if(!input.size)break;
                }
                auto z=ZSTD_decompressStream(d.get(),&out,&input);
                if(ZSTD_isError(z))throw std::runtime_error(ZSTD_getErrorName(z));
            }
            valid=out.pos/512;current=0;
            if(valid==0)throw std::runtime_error("prefix ended");
        }
        return decoded[current++];
    }
};
} // namespace v2
