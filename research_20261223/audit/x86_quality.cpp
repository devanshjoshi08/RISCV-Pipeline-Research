// Stream a bounded prefix of v1 (gzip) or v2 (zstd) ChampSim records.
// Validate explicit/implicit branch type and virtual-address memory continuity.
// Shadow memory is updated by stores after checking all reads of the same record.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#include <map>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <zlib.h>
#include <zstd.h>
using U=uint64_t;
using B=uint8_t;
struct Inst {
   U pc;
   B mark,taken,dst[2],src[4];
   U wr[2],rd[4];
   U wrpa[2],rdpa[4];
   B rsz[4],wsz[2],priv,typ,res[8];
   B rval[4][64],wval[2][64];
};
static_assert(sizeof(Inst)==512&&offsetof(Inst,wrpa)==64&&offsetof(Inst,rval)==128&&offsetof(Inst,wval)==384);
template<size_t N> bool has(const B (&x)[N], B n){return std::find(x,x+N,n)!=x+N;}
struct Branch {U succ[2]{};bool mixed[2]{};U n[2]{};};
struct Shadow {std::array<B,64> rd{},wr{};U known=0,stored=0;};
struct Check {
  bool v2;
  std::unordered_map<U,Shadow> shadow;
  std::unordered_map<U,Branch> sites;
  std::unordered_set<uint32_t> pc32;
  U n=0,marked=0,cond=0,nt=0,cond_miss=0,cond_extra=0,cond_unmarked=0,unwritten_pc=0;
  U wrong_flag=0,cond_noflags=0,bad_ft=0,unstable=0,kernel_pc=0,repeat_ip=0,repeat_ip_mem=0;
  U loads=0,stores=0,multi_load=0,multi_store=0,both=0,rmw=0,pa=0,malformed_size=0,bad_type=0;
  U src_nz=0,dst_nz=0,wr_bytes=0,rd_bytes=0,raw=0,raw_bad=0,read_after_read=0,read_after_read_bad=0;
  U raw_loads=0,raw_load_bad=0,has_flag=0,have_type=0,trace3=0,branch_src_only=0;
  U lastpc=0,lastcond=0,lasttaken=0,markednt_other=0,implicit=0,intype_ct=0;
  U bad_uncond=0,nonsucc=0,prevbranch=0,prevmark=0,prevtaken=0,maxreads=0,maxwrites=0;
  U conditional_lowflag=0,sites_both=0,same_target=0;
  void access(U addr,unsigned size,B* data,bool store) {
     if(!addr){if(size)malformed_size++;return;}
     if(size==0||size>64){malformed_size++;return;}
     bool known=false,bad=false;
     if(std::any_of(data,data+size,[](B x){return x!=0;})) (store?dst_nz:src_nz)++;
     for(unsigned i=0;i<size;i++){
        U a=addr+i;auto &b=shadow[a>>6];unsigned k=a&63;U flag=U{1}<<k;
        if(store){
           wr_bytes++;b.wr[k]=data[i];b.stored|=flag;b.known&=~flag;
        }else{
           rd_bytes++;
           if(b.stored&flag){
              raw++;known=true;
              if(b.wr[k]!=data[i]){raw_bad++;bad=true;}
           }
           if(b.known&flag){read_after_read++;read_after_read_bad+=(b.rd[k]!=data[i]);}
           b.rd[k]=data[i];b.known|=flag;
        }
     }
     raw_loads+=known;raw_load_bad+=bad;
  }
  void step(Inst &a){
     assert(a.mark<=1&&a.taken<=1&&a.pc!=0);
     n++;
     if(lastcond){
        auto &b=sites[lastpc];auto &succ=b.succ[lasttaken];
        if(succ&&succ!=a.pc)b.mixed[lasttaken]=true;
        succ=a.pc;
        if(!lasttaken&&!(a.pc>lastpc&&a.pc-lastpc<=15))bad_ft++;
     }
     if(lastpc&&a.pc==lastpc){repeat_ip++;repeat_ip_mem+=a.rd[0]||a.wr[0];}
     if(lastpc&&!prevbranch&&a.pc!=lastpc&&!(a.pc>lastpc&&a.pc-lastpc<=15))nonsucc++;
     kernel_pc+=a.pc>>63;
     bool rdpc=has(a.src,26),wrpc=has(a.dst,26),sp=has(a.src,6)||has(a.dst,6),flag=has(a.src,25),other=false;
     for(auto r:a.src)other|=r!=0&&r!=6&&r!=26&&r!=25;
     bool old=rdpc&&wrpc&&!sp&&(flag||other);
     bool explicit_type=v2&&(a.res[1]&1);
     bool conditional=explicit_type?a.res[0]==2:old;
     bool branch=explicit_type?a.res[0]!=7:wrpc;
     if(v2){
        have_type+=explicit_type;trace3+=a.res[2]==3;has_flag+=(a.res[1]&2)!=0;
        bad_type+=a.res[0]>7||a.priv>1||a.typ>2;
        wrong_flag+=branch!=a.mark;
        intype_ct+=a.res[0]!=7;
        conditional_lowflag+=conditional&&!(a.res[1]&2);
        bad_uncond+=branch&&!conditional&&!a.taken;
     }
     marked+=a.mark;implicit+=old;unwritten_pc+=a.mark&&!wrpc;
     cond_miss+=conditional&&!old;cond_extra+=!conditional&&old;
     branch_src_only+=a.mark&&!rdpc&&!wrpc;
     if(conditional){
        cond++;nt+=!a.taken;cond_noflags+=!flag;cond_unmarked+=!a.mark;
        auto &b=sites[a.pc];b.n[a.taken]++;pc32.insert(a.pc);
     }else if(a.mark&&!a.taken)markednt_other++;
     unsigned nr=0,nw=0;
     for(U x:a.rd)nr+=x!=0;for(U x:a.wr)nw+=x!=0;
     loads+=nr;stores+=nw;multi_load+=nr>1;multi_store+=nw>1;
     both+=nr&&nw;rmw+=nr&&nw&&a.rd[0]==a.wr[0];
     maxreads=std::max<U>(nr,maxreads);maxwrites=std::max<U>(nw,maxwrites);
     if(v2){
        for(int j=0;j<4;j++){pa+=a.rdpa[j]!=0;access(a.rd[j],a.rsz[j],a.rval[j],false);}
        for(int j=0;j<2;j++){pa+=a.wrpa[j]!=0;access(a.wr[j],a.wsz[j],a.wval[j],true);}
     }
     lastpc=a.pc;lastcond=conditional;lasttaken=a.taken;prevbranch=branch;
  }
  void report(){
     U pc_count=sites.size(),pc_collisions=sites.size()-pc32.size();
     for(auto &pair:sites){auto &b=pair.second;unstable+=(b.mixed[0]||b.mixed[1]);
       sites_both+=b.n[0]&&b.n[1];same_target+=b.n[0]&&b.n[1]&&b.succ[0]==b.succ[1];}
#define SHOW(x) std::cout<<#x<<"="<<x<<" "
     SHOW(n);SHOW(marked);SHOW(cond);SHOW(nt);SHOW(implicit);SHOW(cond_miss);SHOW(cond_extra);
     SHOW(cond_unmarked);SHOW(unwritten_pc);SHOW(cond_noflags);SHOW(markednt_other);SHOW(bad_ft);
     SHOW(unstable);SHOW(same_target);SHOW(pc_count);SHOW(sites_both);SHOW(pc_collisions);SHOW(kernel_pc);
     SHOW(nonsucc);SHOW(repeat_ip);SHOW(repeat_ip_mem);SHOW(loads);SHOW(stores);SHOW(multi_load);SHOW(multi_store);
     SHOW(both);SHOW(rmw);SHOW(maxreads);SHOW(maxwrites);SHOW(pa);SHOW(malformed_size);SHOW(bad_type);
     SHOW(have_type);SHOW(trace3);SHOW(has_flag);SHOW(wrong_flag);SHOW(bad_uncond);SHOW(src_nz);SHOW(dst_nz);
     SHOW(rd_bytes);SHOW(wr_bytes);SHOW(raw);SHOW(raw_bad);SHOW(read_after_read);SHOW(read_after_read_bad);
     SHOW(raw_loads);SHOW(raw_load_bad);std::cout<<"\n";
#undef SHOW
  }
};
int main(int argc,char **argv){
   assert(argc==4);
   U limit=strtoull(argv[3],nullptr,10); Check c{};c.v2=std::atoi(argv[1])==2;
   if(c.v2){
      std::ifstream in(argv[2],std::ios::binary);assert(in);
      in.seekg(0,std::ios::end);std::vector<char> d(in.tellg());in.seekg(0);in.read(d.data(),d.size());assert(in.good());
      ZSTD_DStream *s=ZSTD_createDStream();assert(s);auto ec=ZSTD_initDStream(s);assert(!ZSTD_isError(ec));
      ZSTD_inBuffer b={d.data(),d.size(),0};std::vector<Inst> chunk(1024);ZSTD_outBuffer out{chunk.data(),chunk.size()*sizeof(Inst),0};
      while(c.n<limit){
         auto ib=b.pos,ob=out.pos;size_t e=ZSTD_decompressStream(s,&out,&b);
         if(ZSTD_isError(e)){std::cerr<<ZSTD_getErrorName(e)<<"\n";return 2;}
         if(out.pos==out.size||e==0||(ib==b.pos&&ob==out.pos)){
            for(size_t j=0;j<out.pos/sizeof(Inst)&&c.n<limit;j++)c.step(chunk[j]);
            if(e==0||(ib==b.pos&&ob==out.pos))break;
            out.pos=0;
         }
      }
      ZSTD_freeDStream(s);
   }else{
      gzFile z=gzopen(argv[2],"rb");assert(z);gzbuffer(z,1<<18);
      Inst x{};while(c.n<limit){int got=gzread(z,&x,64);if(got!=64)break;c.step(x);}gzclose(z);
   }
   c.report();
}
