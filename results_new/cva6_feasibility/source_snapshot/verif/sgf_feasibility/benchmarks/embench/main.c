#include "support.h"
#include "../runtime.h"

void initialise_board(void) {}
void start_trigger(void) { cva6_bench_start(); }
void stop_trigger(void) {}

int main(void) {
    volatile int result;
    int correct;

    initialise_board();
    initialise_benchmark();
    warm_caches(1);
    start_trigger();
    result = benchmark();
    stop_trigger();
    correct = verify_benchmark(result);
    cva6_bench_finish(((uint64_t)(uint32_t)correct << 32) |
                      (uint64_t)(uint32_t)result);
}
