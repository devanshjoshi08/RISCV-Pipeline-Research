#ifndef CVA6_SGF_BENCH_RUNTIME_H
#define CVA6_SGF_BENCH_RUNTIME_H

#include <stdint.h>

#define CVA6_BENCH_DONE_ADDR  UINT64_C(0x8003f000)
#define CVA6_BENCH_START_ADDR UINT64_C(0x8003f008)

void cva6_bench_start(void);
void cva6_bench_finish(uint64_t signature) __attribute__((noreturn));
void cva6_assert_fail(void) __attribute__((noreturn));

#endif
