// Stream 64-byte x86 prefixes, retaining one successor for the official DPC4 decoder.
#include "instruction.h"
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <zlib.h>
using U=uint64_t;
using R=input_instr;
static_assert(sizeof(R)==64);
template<size_t N>bool has(const unsigned char(&regs)[N],unsigned id){return std::find(regs,regs+N,id)!=regs+N;}
constexpr U headroom=8192;
struct Site{
 U target[2]{},n[2]{},writer=0;
 int previous=-1;bool unstable[2]{};
};
struct Load{U n=0,addr=0,id=0;};
struct Stream{
 std::unordered_map<U,Site>site;
 std::unordered_map<U,Load>seen_load;
 std::unordered_map<U,int>class_at;
 std::unordered_set<uint32_t>pc32;
 U pos=0,branches=0,marked=0,conditional=0,nt=0,invalid_nt=0,unexpected_nt_len=0,noflags=0,unmarked_cond=0;
 U missing_ip=0,direction_override=0,nonbranch_jump=0,kernel=0,entry=0,flags_written=0,noflagproducer=0,oldflag=0;
 U repeated=0,inconsistent=0,unstable=0,mixed=0,bothsame=0,pcclass=0,kcond=0;
 U ip_loads=0,loads=0,other_writes=0,unknown_reads=0,other_reads=0,only_1load=0,reused=0,addr_conflict=0,pcsame=0;
 U wrongbranch=0,source_only=0,firstid=0,lastid=0,flag_input=0,ipdst=0,not_branch_marked=0;
 U implicit_nt=0,gaps=0;
 std::array<U,256>w{},r{},last{};
 std::array<U,8>types{};
 std::unordered_map<U,Load>simple_load;
 U load_checked=0,load_changed=0,base_without_writer=0,lastgap=0,prev_ip=0;
 U old_ip=0,flag_mu=0,last_flag_load=0,flag_load=0,flag_direct=0;
 U cond_extra=0,neverwritten_uses=0;
 std::array<U,256> contradictions{};
 U conflict_id=0,worst=0;
 FILE *ctrl=nullptr;
 void add(const R&a,const R&next){
   ++pos;
   assert(a.is_branch<2&&a.branch_taken<2&&a.ip&&next.ip);
   ooo_model_instr model(0,a);
   auto kind=model.branch;
   bool wi=has(a.destination_registers,26),ri=has(a.source_registers,26),rf=has(a.source_registers,25);
   bool rs=has(a.source_registers,6),ws=has(a.destination_registers,6),ro=false;
   unsigned nr=0,only=0;
   for(unsigned id:a.source_registers)if(id){
      nr++;only=id;r[id]++;
      if(id!=26&&id!=25&&id!=6){ro=true;other_reads++;if(!last[id])unknown_reads++;}
   }
   bool cond=wi&&ri&&!rs&&!ws&&(rf||ro);
   assert((kind==BRANCH_CONDITIONAL)==cond);
   branches+=model.is_branch;marked+=a.is_branch;types[kind]++;ipdst+=wi;
   missing_ip+=a.is_branch&&!wi;direction_override+=a.branch_taken!=model.branch_taken;
   wrongbranch+=bool(a.is_branch)!=model.is_branch;
   not_branch_marked+=model.is_branch&&kind==NOT_BRANCH;
   implicit_nt+=a.is_branch&&!a.branch_taken&&kind!=BRANCH_CONDITIONAL;
   kernel+=a.ip>>63;
   entry+=a.ip==0xffffffff818011b0ULL;
   pcsame+=a.ip==next.ip;
   if(!wi&&a.ip!=next.ip&&!(next.ip>a.ip&&next.ip-a.ip<=15)){gaps++;lastgap=pos;}
   if(cond&&!a.branch_taken&&(next.ip<=a.ip||next.ip>a.ip+15))lastgap=pos;
   if(!model.is_branch&&a.ip!=next.ip&&!(next.ip>a.ip&&next.ip-a.ip<=15))nonbranch_jump++;
   if(model.is_branch){
      auto ret=class_at.emplace(a.ip,kind);
      if(!ret.second&&ret.first->second!=int(kind))pcclass++;
   }
   if(cond){
      ++conditional;
      old_ip+=last[26]>last[25];flag_mu+=last[25]?pos-last[25]:0;
      flag_load+=last_flag_load==last[25]&&last[25];flag_direct+=last[25]&&last[25]+1==pos;
      cond_extra+=ro;nt+=!a.branch_taken;noflags+=!rf;unmarked_cond+=!a.is_branch;kcond+=a.ip>>63;
      if(!a.branch_taken){
         auto n=next.ip-a.ip;
         invalid_nt+=!n||n>15;
         unexpected_nt_len+=(n!=2&&n!=6);
      }
      if(rf){
         noflagproducer+=!last[25];
         oldflag+=!last[25]||pos-last[25]>64;
         flag_input++;
      }
      pc32.insert(a.ip);
      auto &s=site[a.ip];auto dir=a.branch_taken;
      auto &t=s.target[dir];
      if(t&&t!=next.ip)s.unstable[dir]=true;
      t=next.ip;s.n[dir]++;
      if(rf&&!ro&&s.previous>=0&&s.writer==last[25]){
          repeated++;inconsistent+=s.previous!=dir;
      }
      s.writer=last[25];s.previous=(rf&&!ro)?int(dir):-1;
      U encoded[2]={a.ip,U(dir)};if(ctrl)assert(std::fwrite(encoded,8,2,ctrl)==2);
   }
   bool load=a.source_memory[0]!=0;
   if(load){
      if(!model.is_branch&&nr==1&&only>=100&&only<=115&&a.destination_registers[0]>=100&&a.destination_registers[0]<=115&&
         !a.destination_registers[1]&&a.destination_registers[0]!=only&&!a.source_memory[1]&&!a.destination_memory[0]&&
         a.ip!=prev_ip&&a.ip!=next.ip){
         auto &m=simple_load[a.ip];
         if(m.n&&m.id==only&&m.n>last[only]&&m.n>lastgap&&m.n+1<pos){
            load_checked++;base_without_writer+=last[only]==0;
            if(m.addr!=a.source_memory[0]){load_changed++;contradictions[only]++;}
         }
         m={pos,a.source_memory[0],only};
      }
      loads++;ip_loads+=ri;
      if(nr==1&&only!=25&&only!=26&&only!=6&&!a.source_memory[1]&&!a.destination_memory[0]){
         only_1load++;auto &m=seen_load[a.ip];
         if(m.n&&m.id==only&&m.n>last[only]&&m.n+1<pos){reused++;addr_conflict+=m.addr!=a.source_memory[0];}
         m={pos,a.source_memory[0],only};
      }
   }
   for(unsigned id:a.destination_registers)if(id){
      ++w[id];last[id]=pos;
      if(id==25){flags_written++;if(load)last_flag_load=pos;}
      if(id!=25&&id!=26&&id!=6)other_writes++;
   }
   prev_ip=a.ip;
 }
 void end(){
   for(const auto&p:site){
      auto&s=p.second;
      bool both=s.n[0]&&s.n[1];mixed+=both;
      unstable+=s.unstable[0]||s.unstable[1];
      bothsame+=both&&s.target[0]==s.target[1];
   }
   U names=0;
   for(unsigned j=1;j<256;j++)if((r[j]||w[j])&&j!=25&&j!=26&&j!=6){
      if(!firstid)firstid=j;
      lastid=j;names++;source_only+=!w[j];if(!w[j])neverwritten_uses+=r[j];
      if(contradictions[j]>worst){worst=contradictions[j];conflict_id=j;}
   }
   U pcs=site.size(),pc_collisions=pcs-pc32.size();
#define O(v) std::cout<<#v<<"="<<(v)<<" "
   O(pos);O(branches);O(marked);O(conditional);O(nt);O(invalid_nt);O(unexpected_nt_len);O(noflags);O(unmarked_cond);
   O(missing_ip);O(direction_override);O(implicit_nt);O(nonbranch_jump);O(gaps);O(kernel);O(entry);O(flags_written);O(noflagproducer);O(oldflag);
   O(repeated);O(inconsistent);O(unstable);O(mixed);O(bothsame);O(pcclass);O(kcond);
   O(ip_loads);O(loads);O(other_writes);O(unknown_reads);O(other_reads);O(only_1load);O(reused);O(addr_conflict);O(pcsame);
   O(wrongbranch);O(source_only);O(firstid);O(lastid);O(names);O(flag_input);O(ipdst);O(not_branch_marked);O(pcs);O(pc_collisions);
   O(load_checked);O(load_changed);O(base_without_writer);O(conflict_id);O(worst);O(neverwritten_uses);
   O(old_ip);O(flag_mu);O(flag_load);O(flag_direct);O(cond_extra);
   for(int j=0;j<8;j++)std::cout<<"t"<<j<<"="<<types[j]<<" ";
#undef O
 }
};
int main(int argc,char**argv){
 assert(argc==4);
 std::ifstream f(argv[1],std::ios::binary);assert(f);
 std::vector<unsigned char> bytes((std::istreambuf_iterator<char>(f)),std::istreambuf_iterator<char>());
 z_stream z{};assert(inflateInit2(&z,31)==Z_OK);z.next_in=bytes.data();z.avail_in=bytes.size();
 U limit=std::strtoull(argv[2],nullptr,10);Stream a;
 if(*argv[3]){a.ctrl=std::fopen(argv[3],"wb");assert(a.ctrl);}
 std::array<R,4096>buf{};U count=0,rem=0;R prev{};
 do{
    z.next_out=reinterpret_cast<unsigned char*>(buf.data());z.avail_out=sizeof(buf);
    int rc=inflate(&z,Z_NO_FLUSH);assert(rc==Z_OK||rc==Z_STREAM_END||rc==Z_BUF_ERROR);
    unsigned used=sizeof(buf)-z.avail_out;
    for(unsigned i=0;i<used/64;i++){
       if(count&&count<=limit)a.add(prev,buf[i]);
       prev=buf[i];count++;
    }
    rem=used%64;
    if(rc==Z_STREAM_END||(!z.avail_in&&z.avail_out))break;
    assert(z.avail_out==0);
 }while(true);
 assert(count*64+rem==z.total_out);
 inflateEnd(&z);if(a.ctrl)std::fclose(a.ctrl);
 std::cout<<"records="<<count<<" residual="<<rem<<" headroom="<<std::max<U>(headroom,count)-headroom<<" ";
 a.end();std::cout<<"\n";
}
