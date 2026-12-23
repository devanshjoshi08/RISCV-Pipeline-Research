// Single-core observer. The exact stock helper is reused on a disjoint
// request array whose times and cutoff are translated by a constant.
// All counts stop at the first zero stride just like the Berti caller.
#include <array>
#include <cassert>
#include <cstdlib>
#include <cstring>
#include <cstdio>
struct Count {
  uint64_t queries=0, any=0, changed=0, first=0, at=0, effective=0, effective_at=0;
};
struct ClockCheck {
  static constexpr int n=L1D_CURRENT_PAGES_TABLE_NUM_BERTI_PER_ACCESS;
  uint64_t origin=std::strtoull(std::getenv("BERTI_ORIGIN"),nullptr,0);
  uint64_t shadow=std::strtoull(std::getenv("BERTI_SHADOW"),nullptr,0);
  Count count[2]{};
  bool primed=false;
  berti mirror{nullptr};
  void inspect(berti& live,bool warm,uint64_t now,uint64_t ptr,uint64_t off,uint64_t cutoff,int* actual) {
    auto& c=count[!warm]; ++c.queries;c.any+=actual[0]!=0;
    if(shadow==0) return;
    mirror.l1d_prev_requests_table_head=live.l1d_prev_requests_table_head;
    const auto mask=L1D_TIME_MASK;
    for(unsigned i=0;i<L1D_PREV_REQUESTS_TABLE_ENTRIES;++i){
      auto& out=mirror.l1d_prev_requests_table[i];
      auto& in=live.l1d_prev_requests_table[i];
      out.page_addr_pointer=in.page_addr_pointer;
      out.time=(primed||i<live.l1d_prev_requests_table_head) ? (in.time+shadow)&mask : 0;
      if(in.page_addr_pointer==ptr) out.offset=in.offset;
    }
    int alt[n]{};
    mirror.l1d_get_berti_prev_requests_table(ptr,off,cutoff+shadow,alt);
    c.first+=actual[0]!=alt[0];
    for(int j=0;j<n;++j) {
      if(alt[j]!=actual[j]){
        if(!c.changed++) c.at=now-origin;
        auto update=[&](const int* list) {
          std::memcpy(mirror.l1d_current_pages_table, live.l1d_current_pages_table, sizeof(live.l1d_current_pages_table));
          for(int k=0;k<n&&list[k];++k)mirror.l1d_add_berti_current_pages_table(ptr,list[k]);
          return mirror.l1d_current_pages_table[ptr];
        };
        auto a=update(alt), b=update(actual);
        for(int k=0;k<L1D_CURRENT_PAGES_TABLE_NUM_BERTI;k++) {
          if(a.lru!=b.lru || a.berti_ctr[k]!=b.berti_ctr[k] || (a.berti_ctr[k]&&a.berti[k]!=b.berti[k])){
            if(!c.effective++) c.effective_at=now-origin;
            break;
          }
        }
        break;
      }
      if(!alt[j]) break;
    }
  }
  ~ClockCheck(){
    auto* f=std::fopen(std::getenv("BERTI_OUT"),"w");assert(f);
    for(auto& c:count) std::fprintf(f,"%llu,%llu,%llu,%llu,%llu,%llu,%llu\n",c.queries,c.any,c.changed,c.first,c.at,c.effective,c.effective_at);
    assert(std::fclose(f)==0);
  }
};
static ClockCheck trial;
