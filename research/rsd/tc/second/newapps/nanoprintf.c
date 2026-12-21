#include "fixture.h"
#define NANOPRINTF_IMPLEMENTATION
#define NANOPRINTF_USE_FIELD_WIDTH_FORMAT_SPECIFIERS 1
#define NANOPRINTF_USE_PRECISION_FORMAT_SPECIFIERS 1
#define NANOPRINTF_USE_FLOAT_FORMAT_SPECIFIERS 0
#define NANOPRINTF_USE_LARGE_FORMAT_SPECIFIERS 0
#define NANOPRINTF_USE_SMALL_FORMAT_SPECIFIERS 0
#define NANOPRINTF_USE_BINARY_FORMAT_SPECIFIERS 0
#define NANOPRINTF_USE_WRITEBACK_FORMAT_SPECIFIERS 0
#include "nanoprintf.h"
char answer[sizeof expected];
static size_t cursor;

void benchmark(void) {
    cursor = 0;
    for (int i=0; i<COUNT; ++i) {
        unsigned x = args[i];
        int signed_x = (int)(x & 0x7fffffff) - 0x40000000;
        size_t available = sizeof answer - cursor;
        int n = npf_snprintf(answer+cursor,available,"%08x %+11d %u %-9s\n",
                            x,signed_x,x,(x & 16) ? "rx" : "transmit");
        if (n < 0 || (size_t)n >= available) { cursor = 0; return; }
        cursor += n;
    }
}

int verify(void) {
    return cursor + 1 == sizeof expected && !memcmp(answer,expected,sizeof answer);
}
