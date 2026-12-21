#include <stdint.h>
#include <string.h>
#include "lz4_input.h"
#include "lz4/lib/lz4.h"

static char packed[LZ4_COMPRESSBOUND(sizeof(input_data))] __attribute__((section(".scratch")));
char result[sizeof(input_data)] __attribute__((section(".scratch")));
static int encoded_bytes, decoded_bytes;
void benchmark(void) {
    encoded_bytes = LZ4_compress_default((const char *)input_data, packed,
                                         sizeof(input_data), sizeof(packed));
    decoded_bytes = encoded_bytes > 0
        ? LZ4_decompress_safe(packed, result, encoded_bytes, sizeof(result)) : -1;
}
int verify(void) {
    return decoded_bytes == sizeof(input_data) && !memcmp(result, input_data, sizeof(result));
}

/* GCC may lower an out-of-line __builtin_memmove to this routine. */
void *memmove(void *dest, const void *src, size_t n) {
    unsigned char *d = dest;
    const unsigned char *s = src;
    if ((uintptr_t)d <= (uintptr_t)s) return memcpy(dest, src, n);
    while (n) {
        --n;
        d[n] = s[n];
    }
    return dest;
}
