#include "jsmn_input.h"
#include "jsmn/jsmn.h"

jsmntok_t result[sizeof(expected) / sizeof(expected[0])] __attribute__((section(".scratch")));
static int n;
void benchmark(void) {
    jsmn_parser parser;
    jsmn_init(&parser);
    n = jsmn_parse(&parser, (const char *)input_data, sizeof(input_data),
                   result, sizeof(result)/sizeof(result[0]));
}
int verify(void) {
    if (n != sizeof(result)/sizeof(result[0])) return 0;
    for (int i = 0; i < n; ++i) {
        const jsmntok_t *t = result + i;
        if (t->type != expected[i][0] || t->start != expected[i][1] ||
            t->end != expected[i][2] || t->size != expected[i][3]) return 0;
    }
    return 1;
}
