/* String-count driver for Attractive Chaos's MIT-licensed PLB khash. */
#include <stddef.h>
#include <string.h>
#include "khash_input.h"

int strcmp(const char *a, const char *b) {
    while (*a && *a == *b) { ++a; ++b; }
    return (unsigned char)*a - (unsigned char)*b;
}
/* A table with 769 buckets fits all 421 keys without a resize. */
void *malloc(size_t n) { (void)n; __builtin_trap(); }
void *realloc(void *p, size_t n) { (void)p; (void)n; __builtin_trap(); }
void *calloc(size_t n, size_t m) { (void)n; (void)m; __builtin_trap(); }
void free(void *p) { (void)p; __builtin_trap(); }
#include "plb/ext/khash.h"
KHASH_MAP_INIT_STR(str, unsigned)
unsigned counts[421];

__attribute__((noinline,noclone)) void khash_main(void) {
    static khint32_t flags[49];
    static const char *keys[769];
    static unsigned values[769];
    khash_t(str) h = {769, 0, 0, 592, flags, keys, values};
    memset(flags, 0xaa, sizeof(flags));
    for (unsigned i=0; i<sizeof(ids)/sizeof(ids[0]); ++i) {
        int inserted;
        khiter_t k = kh_put(str, &h, words[ids[i]], &inserted);
        if (inserted) kh_val(&h, k) = 1;
        else ++kh_val(&h, k);
    }
    for (unsigned i=0; i<421; ++i) {
        khiter_t k = kh_get(str, &h, words[i]);
        counts[i] = k==kh_end(&h) ? 0 : kh_val(&h, k);
    }
}
void benchmark(void) { khash_main(); }
int verify(void) { return memcmp(expected, counts, sizeof(counts))==0; }
