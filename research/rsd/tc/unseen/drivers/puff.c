#include <string.h>
#include "puff_input.h"
#include "zlib/contrib/puff/puff.h"

unsigned char result[sizeof(expected)] __attribute__((section(".scratch")));
static int status;
static unsigned long n, m;
void benchmark(void) {
    n = sizeof(result);
    m = sizeof(input_data);
    status = puff(result, &n, input_data, &m);
}
int verify(void) {
    return status == 0 && n == sizeof(result) && m == sizeof(input_data) &&
           !memcmp(result, expected, sizeof(result));
}
