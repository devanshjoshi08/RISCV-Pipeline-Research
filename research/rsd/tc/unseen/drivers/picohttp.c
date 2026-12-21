#include "picohttp_input.h"
#include "picohttpparser/picohttpparser.h"

struct request {
    const char *method, *path;
    size_t method_len, path_len, count;
    int consumed, minor;
    struct phr_header headers[8];
};
struct request result[REQUESTS] __attribute__((section(".scratch")));
static size_t off;

void benchmark(void) {
    off = 0;
    for (unsigned i = 0; i < REQUESTS; ++i) {
        struct request *r = result + i;
        r->count = 8;
        r->consumed = phr_parse_request((const char *)input_data + off, sizeof(input_data) - off,
            &r->method, &r->method_len, &r->path, &r->path_len, &r->minor,
            r->headers, &r->count, 0);
        if (r->consumed <= 0) return;
        off += r->consumed;
    }
}

int verify(void) {
    if (off != sizeof(input_data)) return 0;
    const char *base = (const char *)input_data;
    const unsigned short *p = expected;
    for (unsigned i = 0; i < REQUESTS; ++i) {
        const struct request *r = result + i;
        if (r->consumed != *p++ || r->minor != *p++ || r->count != *p++ ||
            r->method != base + *p++ || r->method_len != *p++ ||
            r->path != base + *p++ || r->path_len != *p++) return 0;
        for (unsigned j = 0; j < r->count; ++j) {
            const struct phr_header *h = r->headers + j;
            if (h->name != base + *p++ || h->name_len != *p++ ||
                h->value != base + *p++ || h->value_len != *p++) return 0;
        }
    }
    return p == expected + sizeof(expected)/sizeof(expected[0]);
}
