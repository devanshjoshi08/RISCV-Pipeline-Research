// Read a contiguous decompressed prefix. No claimed frame checksum at EOF.
#pragma once
#include "cbp.h"
#include <fstream>
#include <zstd.h>
struct V2 {
    u64 pc;
    u8 br,taken,dst[2],src[4];
    u64 sto[2],ld[4],psto[2],pld[4];
    u8 lsize[4],ssize[2],priv,type,branch_type,features,tracer,other[5];
    u8 lval[4][64],sval[2][64];
};
static_assert(sizeof(V2)==512 && offsetof(V2,branch_type)==120 && offsetof(V2,lval)==128 && offsetof(V2,sval)==384);
struct V2Reader {
    std::vector<u8> raw;
    ZSTD_DStream* stream;
    ZSTD_inBuffer source{};
    V2Reader(const std::string &f) {
        std::ifstream in(f,std::ios::binary|std::ios::ate);
        require(bool(in),"missing zstd trace");
        auto n=in.tellg();require(n>0 && n<=(1LL<<30),"unexpected input size");
        in.seekg(0);raw.resize(n);in.read(reinterpret_cast<char*>(raw.data()),n);
        require(bool(in),"short read");
        stream=ZSTD_createDStream();require(stream,"zstd init");
        require(!ZSTD_isError(ZSTD_initDStream(stream)),"init failed");
        source={raw.data(),raw.size(),0};
    }
    V2Reader(const V2Reader&)=delete;
    ~V2Reader(){ZSTD_freeDStream(stream);}
    template<class Fn> int scan(int cap,Fn&& consume) {
        std::vector<V2> block(512);
        int n=0;
        while(n<cap) {
            ZSTD_outBuffer sink={block.data(),sizeof(V2)*block.size(),0};
            while(sink.pos<sink.size) {
               auto pos=source.pos, old=sink.pos;
               size_t r=ZSTD_decompressStream(stream,&sink,&source);require(!ZSTD_isError(r),"invalid zstd");
               if(pos==source.pos && old==sink.pos)break;
            }
            size_t k=sink.pos/sizeof(V2);
            for(size_t i=0;i<k && n<cap;++i) consume(++n,block[i]);
            if(sink.pos<sink.size) {require(source.pos==source.size,"short decompression");break;}
        }
        return n;
    }
};
