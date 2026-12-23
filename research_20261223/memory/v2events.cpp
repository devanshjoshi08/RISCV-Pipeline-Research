// Emit little-endian 40-byte records to stdout. Format Python struct <6I2Q.
// Fields: macro n=SSN (1-based), address-ready cycle, in-order retirement,
// store data-ready/load done, width, write=1/read=0, VA, PC.
// Ties put all stores before all loads, within-group ascending SSN.
// Input includes warmup. Filter reported loads only by n > skip.
#include "qsample.h"
int main(int argc,char** argv)try{
    require(argc==4,"v2events END CONFIG path");
    QSample q(stoi(argv[2]));q.ingest(argv[3],stoi(argv[1]));
    for(const auto& o:q.ops){
        u32 h[6]={u32(o.n),u32(o.addr),u32(o.retire),u32(o.data),u32(o.width),u32(o.write)};
        u64 p[2]={o.ea,o.pc};
        require(fwrite(h,sizeof(h),1,stdout)==1&&fwrite(p,sizeof(p),1,stdout)==1,"short write");
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
