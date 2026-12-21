#include <string.h>
#include "libcsv_input.h"
#include "libcsv/csv.h"

static unsigned char field[256] __attribute__((section(".scratch")));
unsigned char result[sizeof(expected)] __attribute__((section(".scratch")));
static size_t pos, rows;
static int ok;

/* libcsv grows one entry buffer. All input fields fit the fixed allocation. */
void *realloc(void *old, size_t n) {
    if ((old && old != field) || n > sizeof(field)) __builtin_trap();
    return field;
}
void free(void *old) {
    if (old && old != field) __builtin_trap();
}

static void emit(void *data, size_t n, void *arg) {
    if (n >= 255 || pos + 1 + n > sizeof(result)) __builtin_trap();
    result[pos++] = (unsigned char)n;
    memcpy(result+pos, data, n);
    pos += n;
}
static void end_row(int term, void *arg) {
    if (pos >= sizeof(result)) __builtin_trap();
    result[pos++] = 255;
    ++rows;
}
void benchmark(void) {
    struct csv_parser parser;
    pos = rows = 0;
    ok = csv_init(&parser, CSV_STRICT | CSV_STRICT_FINI) == 0 &&
         csv_parse(&parser, input_data, sizeof(input_data), emit, end_row, NULL) == sizeof(input_data) &&
         csv_fini(&parser, emit, end_row, NULL) == 0;
    csv_free(&parser);
}
int verify(void) {
    return ok && rows == ROWS && pos == sizeof(expected) && !memcmp(result, expected, pos);
}
