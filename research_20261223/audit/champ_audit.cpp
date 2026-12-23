// Verify cached 9-byte conditional-only streams independently against original
// 64-byte x86 records, checking direction labels, PC transforms and chronology.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <map>
#include <unordered_map>
#include <unordered_set>
struct Inst {
  uint64_t ip;
  uint8_t branch, taken, dst[2], src[4];
  uint64_t wr[2], rd[4];
};
static_assert(sizeof(Inst)==64);
struct Site {
  uint64_t target[2]{}, count[2]{};
  bool inconsistent[2]{};
};
template<size_t n> bool contains(const uint8_t (&a)[n], uint8_t k) {
  return std::find(a,a+n,k)!=a+n;
}
extern "C" int audit(const Inst* x,int n,const uint8_t* br,int m,uint64_t *o) {
  std::unordered_map<uint64_t,Site> sites;
  std::unordered_set<uint32_t> slim;
  int j=0;
  for(int k=0;k<n;k++) {
    auto &i=x[k];
    if (i.branch>1||i.taken>1||i.ip==0) return 1;
    bool rdsp=contains(i.src,6), rdip=contains(i.src,26), flags=contains(i.src,25);
    bool wrsp=contains(i.dst,6), wrip=contains(i.dst,26);
    bool other=false;
    for(auto r:i.src) other|=r!=0&&r!=6&&r!=25&&r!=26;
    bool cond=wrip&&!rdsp&&!wrsp&&rdip&&(flags||other);
    o[0]+=i.branch;
    o[1]+=wrip;
    o[2]+=i.branch&&!wrip;
    o[3]+=!i.branch&&wrip;
    o[4]+=i.taken&&!i.branch;
    o[5]+=i.rd[0]!=0;
    o[6]+=i.rd[1]!=0;
    o[7]+=i.wr[0]!=0;
    o[8]+=i.wr[1]!=0;
    o[9]+=i.rd[0]&&i.wr[0];
    o[10]+=k>0 && x[k-1].ip==i.ip;
    o[11]+=k>0 && x[k-1].ip==i.ip && (i.wr[0]||i.rd[0]);
    if(!cond) {
      if(i.branch&&!i.taken) o[12]++;
      continue;
    }
    o[13]+=!flags;
    o[14]+=!i.branch;
    if(9*j+9>m) return 2;
    uint32_t t,ord;
    std::memcpy(&t,br+9*j,4);
    std::memcpy(&ord,br+9*j+4,4);
    if(t!=uint32_t(i.ip<<2)||ord!=uint32_t(k+1)||br[9*j+8]!=i.taken) return 3;
    j++;
    o[15]+=ord<=500000;
    o[16]+=i.taken;
    auto &s=sites[i.ip];
    slim.insert(t);
    ++s.count[i.taken];
    if (k+1>=n) continue;
    auto next=x[k+1].ip;
    auto &succ=s.target[i.taken];
    if(succ && succ!=next) s.inconsistent[i.taken]=true;
    succ=next;
    if (!i.taken && !(next>i.ip&&next-i.ip<=15)) ++o[17];
  }
  if(9*j!=m) return 4;
  o[18]=j;
  o[19]=sites.size();
  o[20]=sites.size()-slim.size();
  for(auto &kv:sites){
    auto &s=kv.second;
    o[21]+=s.inconsistent[0]||s.inconsistent[1];
    o[22]+=s.count[0]&&s.count[1];
    o[23]+=s.count[0]&&s.count[1]&&s.target[0]==s.target[1];
    o[24]+=s.count[0]+s.count[1]<16;
    o[25]+=std::min(s.count[0],s.count[1]);
    o[26]=std::max(o[26],s.count[0]+s.count[1]);
  }
  return 0;
}
