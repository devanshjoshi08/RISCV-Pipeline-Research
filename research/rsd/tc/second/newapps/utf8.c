#include "fixture.h"
#define UTF8_NO_STD_MALLOC
#include "utf8.h"
int32_t answer[COUNT];
static int ok;

void benchmark(void) {
    const utf8_int8_t *p = (const utf8_int8_t*)source;
    const utf8_int8_t malformed[][8] = {"ab\x80","\xc0\xaf","\xe2\x28\xa1","\xf0\x90\x80"};
    ok = 0;
    if (utf8valid(p) || utf8len(p)!=COUNT) return;
    for (int j=0; j<4; ++j) if (!utf8valid(malformed[j])) return;
    for (int i=0; i<COUNT; ++i) {
        utf8_int32_t cp;
        p = utf8codepoint(p, &cp);
        answer[i] = cp;
    }
    ok = p == (const utf8_int8_t*)source + sizeof source - 1;
}

int verify(void) { return ok && !memcmp(answer,expected,sizeof answer); }
