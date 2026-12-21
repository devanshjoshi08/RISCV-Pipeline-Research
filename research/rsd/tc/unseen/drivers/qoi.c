#include <stddef.h>
#include "qoi_input.h"

#define QOI_IMPLEMENTATION
#define QOI_NO_STDIO
#define QOI_MALLOC(n) acquire(n)
#define QOI_FREE(p) ((void)0)
static unsigned char packed[WIDTH * HEIGHT * 4 + 22] __attribute__((section(".scratch")));
unsigned char result[sizeof(input_data)] __attribute__((section(".scratch")));
static unsigned allocation;
static void *acquire(size_t n) {
    if (allocation++ == 0 && n <= sizeof(packed)) return packed;
    if (allocation == 2 && n <= sizeof(result)) return result;
    __builtin_trap();
}
#include "qoi/qoi.h"

static qoi_desc decoded;
static int encoded_bytes, ok;
void benchmark(void) {
    allocation = 0;
    const qoi_desc src = {WIDTH, HEIGHT, 3, QOI_SRGB};
    ok = qoi_encode(input_data, &src, &encoded_bytes) == packed &&
         qoi_decode(packed, encoded_bytes, &decoded, 3) == result;
}

int verify(void) {
    return ok && decoded.width == WIDTH && decoded.height == HEIGHT &&
           decoded.channels == 3 && decoded.colorspace == QOI_SRGB &&
           !memcmp(input_data, result, sizeof(result));
}
