#include "runtime.h"

#include <stddef.h>

static volatile uint64_t *const start_marker =
    (volatile uint64_t *)(uintptr_t)CVA6_BENCH_START_ADDR;
static volatile uint64_t *const done_marker =
    (volatile uint64_t *)(uintptr_t)CVA6_BENCH_DONE_ADDR;

void cva6_bench_start(void) {
    __asm__ volatile("" ::: "memory");
    __asm__ volatile("fence rw, rw" ::: "memory");
    *start_marker = UINT64_C(1);
    __asm__ volatile("fence rw, rw" ::: "memory");
}

void cva6_bench_finish(uint64_t signature) {
    __asm__ volatile("" ::: "memory");
    __asm__ volatile("fence rw, rw" ::: "memory");
    *done_marker = signature;
    __asm__ volatile("fence rw, rw" ::: "memory");
    for (;;) __asm__ volatile("wfi");
}

void cva6_assert_fail(void) {
    cva6_bench_finish(UINT64_C(0xffffffffffffffff));
}

void *memcpy(void *dst, const void *src, size_t count) {
    unsigned char *d = dst;
    const unsigned char *s = src;
    while (count--) *d++ = *s++;
    return dst;
}

void *memmove(void *dst, const void *src, size_t count) {
    unsigned char *d = dst;
    const unsigned char *s = src;
    if (d < s) {
        while (count--) *d++ = *s++;
    } else {
        d += count;
        s += count;
        while (count--) *--d = *--s;
    }
    return dst;
}

void *memset(void *dst, int value, size_t count) {
    unsigned char *d = dst;
    while (count--) *d++ = (unsigned char)value;
    return dst;
}

int memcmp(const void *left, const void *right, size_t count) {
    const unsigned char *a = left;
    const unsigned char *b = right;
    while (count--) {
        if (*a != *b) return (int)*a - (int)*b;
        ++a;
        ++b;
    }
    return 0;
}

size_t strlen(const char *s) {
    size_t count = 0;
    while (*s++) ++count;
    return count;
}

int abs(int value) { return value < 0 ? -value : value; }
int printf(const char *format, ...) { (void)format; return 0; }
int puts(const char *s) { (void)s; return 0; }
int putchar(int c) { return c; }
double fabs(double value) { return value < 0.0 ? -value : value; }
float fabsf(float value) { return value < 0.0f ? -value : value; }
