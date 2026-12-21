#include "fixture.h"
#include "heatshrink_decoder.h"
unsigned char answer[sizeof expected + 1];
static int ok;
static heatshrink_decoder ctx;
void benchmark(void) {
    size_t in = 0, out = 0;
    ok = 0;
    heatshrink_decoder_reset(&ctx);
    while (in < sizeof source) {
        size_t consumed;
        if (heatshrink_decoder_sink(&ctx,(uint8_t*)source+in,sizeof source-in,&consumed)<0 ||
            !consumed) return;
        in += consumed;
        for (;;) {
            size_t produced;
            HSD_poll_res r = heatshrink_decoder_poll(&ctx,answer+out,sizeof answer-out,&produced);
            if (r < 0) return;
            out += produced;
            if (out > sizeof expected) return;
            if (r == HSDR_POLL_EMPTY) break;
            if (!produced) return;
        }
    }
    ok = heatshrink_decoder_finish(&ctx) == HSDR_FINISH_DONE && out == sizeof expected;
}
int verify(void) { return ok && !memcmp(answer,expected,sizeof expected); }
