// Independent parser for the CBP2025 compressed architectural stream.
// Never infer micro-op count from the post-execution data except to diagnose it.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
#include <zlib.h>
using U=uint64_t; using B=uint8_t;
struct Input {
  std::vector<B> raw;
  size_t p=0;
  Input(const char* name){
    gzFile f=gzopen(name,"rb");assert(f);gzbuffer(f,1<<18);
    while(true){size_t q=raw.size();raw.resize(q+(1<<20));int k=gzread(f,raw.data()+q,1<<20);assert(k>=0);raw.resize(q+k);if(!k)break;}
    assert(gzeof(f));assert(gzclose(f)==Z_OK);
  }
  U word(){assert(p+8<=raw.size());U n;std::memcpy(&n,&raw[p],8);p+=8;return n;}
  B byte(){assert(p<raw.size());return raw[p++];}
  B flag(){B v=byte();assert(v<2);return v;}
};
struct Site{
  U count=0,minpieces=999,maxpieces=0,extra=0,simd=0,nonsimd=0;
  U values[2]{},outcomes[2][2]{};
};
struct Event{
  U pc,kind,extra,fields;
};
int main(int argc,char** argv){
  assert(argc==2);
  Input in(argv[1]); U n=0,br=0,taken=0,back=0,exits=0,sat=0;
  U ld=0,st=0,multidest=0,vd=0,vs=0,vhi=0,vlo=0,mbad=0,cbad=0,order=0,prev=0,flags=0;
  U simd_multi=0,simd_multi_bad=0,readzero_drop=0,readzero_multisrc=0,duplicate_operand=0;
  U misaligned=0,misaligned_pc=0,aliaspc=0,hybrid=0,load_0=0;
  U dynamic_count=0,allvariable=0,allvarops=0,static_v=0,static_ambiguous=0,var_count=0;
  U n0=0,n1=0,n2=0,n3=0,cond8=0,cond16=0,cond32=0,vulnerable_sites=0,conditional_sites=0;
  U invalid_taken_pc4=0,abrupt_nt=0;
  std::unordered_map<U,Site> stat;
  std::unordered_map<U,bool> backward;
  std::unordered_map<U,U> targets;
  std::vector<Event> events;events.reserve(2400000);
  while(in.p<in.raw.size()){
    U pc=in.word(),type=in.byte(),next=pc+4,hit=0,size=0,base=0,offset=0;
    if(n){if(prev!=pc)order++;if(!events.empty()&&events.back().kind==3&&prev!=pc)cbad++;}
    n++;
    misaligned_pc+=(pc&3)!=0;
    assert(type<=11&&type!=8);
    if(type==1||type==2){
      U addr=in.word();size=in.byte();base=in.flag();if(type==2)offset=in.flag();
      ld+=type==1;st+=type==2;load_0+=size==0;
      misaligned+=size&&addr%size!=0;
    }else if((type>=3&&type<=5)||type>=9){
      hit=in.flag();if(hit)next=in.word();else assert(type==3);
      if(type==3){
        br++;taken+=hit;back+=next<pc;
        if(hit){
          invalid_taken_pc4+=next==pc+4;
          if(targets.count(pc)&&targets[pc]!=next)aliaspc++;
          targets[pc]=next;
          backward[pc]=next<pc;
        }else{
          exits+=backward[pc];
          abrupt_nt+=next<pc;
        }
        if(back>=255)sat++;
      }
    }
    prev=next;
    unsigned ni=in.byte(); std::array<B,256> src{},dst{};
    for(unsigned k=0;k<ni;k++){src[k]=in.byte();assert(src[k]<=65);}
    if(ni>1&&src[0]==65){
      readzero_multisrc++;
      for(unsigned k=1;k<ni;k++)readzero_drop+=src[k]!=65;
    }
    unsigned no=in.byte();multidest+=no>1;
    for(unsigned k=0;k<no;k++){dst[k]=in.byte();assert(dst[k]<=65);flags+=dst[k]==64;}
    U nv=0,nh=0;bool missed=false;
    for(unsigned j=0;j<no;j++){
      if(j&&std::find(src.begin(),src.begin()+ni,dst[j-1])!=src.begin()+ni)duplicate_operand++;
      in.word();
      if(32<=dst[j]&&dst[j]<=63){
        nv++;
        if(in.word()!=0)nh++;
        else if(j+1<no)missed=true;
      }
    }
    auto &s=stat[pc];s.count++;
    if(nv){vd+=nv;vs++;vhi+=nh;vlo+=nv-nh;simd_multi+=nv>1;simd_multi_bad+=nv>1&&missed;}
    if(type==1){U pieces=no+nh-base; if(!pieces||!size||size%pieces!=0)mbad++;}
    U pieces=type==2?std::max<U>(1,ni-1-offset)+base:std::max<U>(1,no)+nh;
    dynamic_count+=pieces;
    s.minpieces=std::min(s.minpieces,pieces);
    s.maxpieces=std::max(s.maxpieces,pieces);
    s.extra+=nh;
    s.simd+=nv>0;s.nonsimd+=nv==0;
    s.values[nh!=0]++;
    events.push_back({pc,type,nh,pieces});
  }
  std::unordered_map<U,U> vulnerable;
  for(auto &kv:stat){
    auto&s=kv.second;
    hybrid+=s.simd&&s.nonsimd;
    static_v+=s.simd!=0;
    if(s.minpieces!=s.maxpieces){
      allvariable++;allvarops+=s.count;
      if(s.simd){static_ambiguous++;var_count+=s.count;}
    }
  }
  U last=~U{0};
  for(U i=0;i<events.size();i++){
    auto&e=events[i];
    auto&s=stat.at(e.pc);
    if(e.kind==3){
      U d=i-last;
      bool exists=last!=~U{0};
      if(exists&&d<=8)cond8++;if(exists&&d<=16)cond16++;if(exists&&d<=32)cond32++;
      vulnerable[e.pc]+=exists&&d<=16;
    }
    if(s.simd&&s.minpieces!=s.maxpieces)last=i;
  }
  conditional_sites=vulnerable.size();for(auto&m:vulnerable)vulnerable_sites+=m.second>0;
#define SHOW(x) std::cout<<#x<<"="<<x<<" "
  SHOW(n);SHOW(br);SHOW(taken);SHOW(back);SHOW(exits);SHOW(sat);
  SHOW(ld);SHOW(st);SHOW(flags);SHOW(multidest);SHOW(vd);SHOW(vs);SHOW(vhi);SHOW(vlo);SHOW(dynamic_count);
  SHOW(mbad);SHOW(cbad);SHOW(order);SHOW(misaligned);SHOW(misaligned_pc);SHOW(load_0);SHOW(aliaspc);SHOW(hybrid);
  SHOW(invalid_taken_pc4);SHOW(abrupt_nt);SHOW(simd_multi);SHOW(simd_multi_bad);SHOW(readzero_multisrc);SHOW(readzero_drop);
  SHOW(duplicate_operand);SHOW(allvariable);SHOW(allvarops);SHOW(static_v);SHOW(static_ambiguous);SHOW(var_count);
  SHOW(cond8);SHOW(cond16);SHOW(cond32);SHOW(conditional_sites);SHOW(vulnerable_sites);std::cout<<"\n";
#undef SHOW
}
