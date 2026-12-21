#include "fixture.h"
#include "cmp.h"
int32_t answer[COUNT*2];
static int ok;
static bool reader(cmp_ctx_t *ctx, void *data, size_t n) {
    size_t *cursor = ctx->buf;
    if (n > sizeof source - *cursor) return false;
    memcpy(data, source+*cursor, n);
    *cursor += n;
    return true;
}

void benchmark(void) {
    size_t cursor = 0;
    uint32_t count;
    cmp_ctx_t ctx;
    ok = 0;
    cmp_init(&ctx,&cursor,reader,NULL,NULL);
    if (!cmp_read_array(&ctx,&count) || count != COUNT) return;
    for (int i=0; i<COUNT; ++i) {
        char key[8];
        uint32_t entries, size = sizeof key;
        if (!cmp_read_map(&ctx,&entries) || entries != 1 || !cmp_read_str(&ctx,key,&size) ||
            size < 2 || size > 4 || key[0]!='k' || key[size]) return;
        answer[2*i] = strtol(key+1,NULL,10);
        if (!cmp_read_int(&ctx,answer+2*i+1)) return;
    }
    ok = cursor == sizeof source;
}

int verify(void) { return ok && !memcmp(answer,expected,sizeof answer); }
