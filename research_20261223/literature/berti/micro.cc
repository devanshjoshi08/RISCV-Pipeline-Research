// Test only the unmodified DPC4 Berti helpers linked from the official build.
// The compiler switch -fno-access-control exposes methods to this caller.
#include <cassert>
#include <cstdio>
#include <cstdint>
#include "berti.h"
static berti b(nullptr);

int main() {
  static_assert(L1D_TIME_BITS == 16);
  constexpr uint64_t mod=1ULL<<16;
  unsigned flipped=0, lost=0;
  std::puts("phase,fill,latency,threshold_mod,first,expected");
  for (uint64_t phase=0;phase<mod;++phase) {
    uint64_t now=mod+phase;
    b.l1d_init_prev_requests_table();
    b.l1d_add_prev_requests_table(1,8,now-60);
    b.l1d_add_prev_requests_table(1,10,now-20);
    b.l1d_add_prev_requests_table(1,12,now-14);
    b.l1d_add_prev_requests_table(1,16,now-10);
    // prefetcher_cache_fill for offset 12, no earlier prefetch.
    uint64_t lat=b.l1d_get_latency_prev_requests_table(1,12,now);
    uint64_t cutoff=now-lat-lat;
    assert((cutoff & L1D_TIME_MASK)==((now-28)&L1D_TIME_MASK));
    int x[L1D_CURRENT_PAGES_TABLE_NUM_BERTI_PER_ACCESS]{};
    b.l1d_get_berti_prev_requests_table(1,12,cutoff,x);
    // Offset 8 alone is at least 28 cycles earlier.
    if (phase==9||phase==10||phase==14||phase==27||phase==28||phase==32782)
      std::printf("%llu,%llu,%llu,%llu,%d,4\n",phase,now,lat,cutoff&L1D_TIME_MASK,x[0]);
    if(x[0]==-4) ++flipped;
    else if(x[0]==0) ++lost;
    else assert(x[0]==4);
  }
  std::printf("phases=%llu reverse=%u suppressed=%u\n",mod,flipped,lost);
}
