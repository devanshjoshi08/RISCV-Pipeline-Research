#include "fixture.h"
#include "ini.h"
unsigned char answer[sizeof expected];
static unsigned cursor;
static int ok;

static int capture(void *arg, const char *section, const char *name, const char *value) {
    (void)arg;
    const char *fields[3] = { section, name, value };
    for (int j=0; j<3; ++j) {
        size_t n = strlen(fields[j])+1;
        if (n > sizeof answer - cursor) return 0;
        memcpy(answer+cursor, fields[j], n);
        cursor += n;
    }
    return 1;
}

void benchmark(void) {
    cursor = 0;
    ok = ini_parse_string((const char*)source, capture, NULL) == 0;
}

int verify(void) {
    return ok && cursor == sizeof expected && !memcmp(answer,expected,sizeof answer);
}
