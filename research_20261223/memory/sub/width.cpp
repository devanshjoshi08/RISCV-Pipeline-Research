#include "range.hh"
#include "../../frontier/cross/v2.hh"
#include <unordered_map>
int main(int argc,char**argv){
   assert(argc==5);
   v2::Stream f(argv[1]);auto*trace=std::fopen(argv[2],"wb");
   auto*width=std::fopen(argv[3],"wb");auto*payload=std::fopen(argv[4],"wb");
   assert(trace&&width&&payload);
   std::unordered_map<std::uint64_t,std::uint32_t> last;
   std::uint32_t store=0;
   for(std::uint32_t i=0;i<1008192;i++){
      auto&r=f.next();assert(!r.address(1)&&!r.address(2)&&!r.address(3)&&!r.address(5));
      assert(r.bytes[121]&1);watch::Range x{};
      x.addr=r.address(0);x.bytes=r.size(0);x.kind=r.bytes[120];x.stores=store;
      if(x.addr){
          assert(x.bytes>0&&x.bytes<=64);
          x.version=last[x.addr>>6];
          watch::Payload p{};p.id=i;
          std::memcpy(p.bytes,r.bytes+128,x.bytes);assert(std::fwrite(&p,sizeof(p),1,payload)==1);
      }
      assert(std::fwrite(&x,sizeof(x),1,width)==1);
      assert(std::fwrite(r.bytes,64,1,trace)==1);
      if(auto a=r.address(4)){
          assert(r.size(4)>0&&r.size(4)<=64);
          last[a>>6]=last[(a+r.size(4)-1)>>6]=++store;
      }
   }
   for(auto p:{trace,width,payload})assert(std::fclose(p)==0);
}
