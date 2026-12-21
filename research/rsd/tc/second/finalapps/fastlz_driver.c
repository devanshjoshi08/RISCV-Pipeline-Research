#include "fastlz.h"
#include "fixture.h"
static unsigned char compressed[COUNT*2];
unsigned char answer[COUNT];
static int ok;
void benchmark(void) {
    int n=fastlz_compress_level(1,source,COUNT,compressed);
    ok=n>0 && n<COUNT && fastlz_decompress(compressed,n,answer,COUNT)==COUNT;
}
int verify(void) { return ok && !memcmp(answer,source,sizeof answer); }
