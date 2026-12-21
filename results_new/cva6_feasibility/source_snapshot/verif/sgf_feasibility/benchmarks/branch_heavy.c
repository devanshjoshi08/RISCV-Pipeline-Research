/* RV64 bare-metal adapter for programs/c/bench_branch_heavy.c.
 * Workload loops, inputs and checksum operations are unchanged. */
#include "runtime.h"

static void use_value(int x) { __asm__ volatile("" :: "r"(x)); }

static int bsearch_arr(volatile int *arr, int n, int target) {
    int lo = 0, hi = n - 1;
    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        if (arr[mid] == target) return mid;
        if (arr[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    }
    return -1;
}

static int collatz(int n) {
    int steps = 0;
    while (n > 1) {
        if (n & 1) n = 3 * n + 1;
        else n >>= 1;
        ++steps;
    }
    return steps;
}

int main(void) {
    volatile int arr[32];
    for (int i = 0; i < 32; ++i) arr[i] = i * 3 + 1;

    cva6_bench_start();
    volatile int checksum = 0;
    for (int t = 0; t < 50; ++t) {
        int target = (t * 7 + 3) % 100;
        checksum += bsearch_arr(arr, 32, target);
    }
    for (int n = 2; n < 30; ++n) {
        int steps = collatz(n);
        checksum += steps;
        use_value(steps);
    }
    for (int i = 0; i < 100; ++i) {
        if (i % 2 == 0) checksum += 1;
        if (i % 3 == 0) checksum += 2;
        if (i % 5 == 0) checksum += 3;
        if (i % 7 == 0) checksum += 4;
    }
    cva6_bench_finish((uint64_t)(uint32_t)checksum);
}
