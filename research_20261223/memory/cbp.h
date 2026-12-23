// CBP-2025 uncracked AArch64 macro records. Format from
// https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <stdexcept>
#include <string>
#include <vector>
#include <zlib.h>
using u8 = uint8_t;
using u64 = uint64_t;
using u32 = uint32_t;
using std::min, std::max;
inline void require(bool b, const char* why) { if(!b) throw std::runtime_error(why); }
inline u64 mask(int bytes) {return bytes>=8 ? ~0ULL : ((1ULL<<(8*bytes))-1);}
struct Inst {
   u64 pc=0,ea=0,target=0;
   u8 type=0,size=0,upd=0,offset=0,taken=0,nin=0,nout=0,base=255;
   u8 src[8]{},dst[8]{};
   u64 value[8]{},high[8]{};
   bool load() const {return type==1;}
   bool store() const {return type==2;}
   bool branch() const {return (type>=3 && type<=5) || type>=9;}
   bool indirect() const {return type==5 || type==10 || type==11;}
   int nvalue() const {return int(nout)-upd;}
   int ndata() const {return int(nin)-1-offset;}
   int addr_inputs() const {return store()? 1+offset : nin;}
   int first() const {return (upd && dst[0]==base) ? 1 : 0;}
   bool scalar() const {return load() && nvalue()==1 && dst[first()]<31 && size<=8;}
};
struct Reader {
    std::vector<u8> data;
    size_t i=0;
    explicit Reader(const std::string& path, size_t maxbytes=96ULL<<20) {
        gzFile file=gzopen(path.c_str(),"rb");
        require(file,"gzopen failed");
        gzbuffer(file,1<<19);
        data.resize(maxbytes);
        int n=gzread(file,data.data(),int(maxbytes));
        require(n>0,"empty or damaged gzip");
        data.resize(n);
        require(gzclose(file)==Z_OK,"gzip trailer invalid");
    }
    template<class T> T get() {
        T x;
        require(i+sizeof(T)<=data.size(),"truncated record");
        memcpy(&x,data.data()+i,sizeof(T)); i+=sizeof(T);
        return x;
    }
    bool next(Inst &a) {
       if (i==data.size()) return false;
       a={}; a.pc=get<u64>(); a.type=get<u8>();
       require(a.type<=11 && a.type!=8,"invalid type");
       if(a.load()||a.store()) {
          a.ea=get<u64>(); a.size=get<u8>(); a.upd=get<u8>();
          if(a.store()) a.offset=get<u8>();
          require(a.size>0 && a.upd<=1 && a.offset<=1 && a.ea+a.size>a.ea,"invalid memory format");
       }
       if(a.branch()) {
          a.taken=get<u8>(); require(a.taken<=1 && (a.taken||a.type==3),"invalid branch");
          a.target = a.taken ? get<u64>() : a.pc+4;
       }
       a.nin=get<u8>(); require(a.nin<=8,"too many sources");
       for(int j=0;j<a.nin;j++) {a.src[j]=get<u8>(); require(a.src[j]<=65,"invalid source");}
       a.nout=get<u8>(); require(a.nout<=8,"too many destinations");
       for(int j=0;j<a.nout;j++) {a.dst[j]=get<u8>(); require(a.dst[j]<=65,"invalid dest");}
       for(int j=0;j<a.nout;j++) {
           auto d=a.dst[j]; a.value[j]=get<u64>();
           if(d>=32 && d<64) a.high[j]=get<u64>();
           if(a.upd && d<32 && std::find(a.src,a.src+a.nin,d)!=a.src+a.nin) {
              require(a.base==255,"ambiguous updated base");
              a.base=d;
           }
       }
       // Some stores (e.g., STXR-like) have a status destination distinct from the base.
       // Preserve this destination and mark the op non-bypassable.
       require(!a.upd || a.base!=255 || a.store(),"missing load base");
       if(a.store()) require(a.nout==a.upd && a.ndata()>=0,"invalid store operands");
       if(a.load()) require(a.nvalue()>0,"invalid load operands");
       return true;
    }
};
inline u64 mix(u64 x) {
   x^=x>>30; x*=0xbf58476d1ce4e5b9ULL; x^=x>>27; x*=0x94d049bb133111ebULL; return x^(x>>31);
}
