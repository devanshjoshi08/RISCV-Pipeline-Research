#include "fixture.h"
#include "cobs.h"
unsigned char answer[sizeof expected], decoded[sizeof source];
static int ok;

void benchmark(void) {
    cobs_encode_result e = cobs_encode(answer,sizeof answer,source,sizeof source);
    ok = !e.status && e.out_len == sizeof answer;
    if (!ok) return;
    cobs_decode_result d = cobs_decode(decoded,sizeof decoded,answer,e.out_len);
    ok = !d.status && d.out_len == sizeof decoded;
}

int verify(void) {
    return ok && !memcmp(answer,expected,sizeof answer) && !memcmp(decoded,source,sizeof decoded);
}
