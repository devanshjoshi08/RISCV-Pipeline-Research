#include "sudoku_input.h"
#define main upstream_main
#include "plb/sudoku/sudoku_v1.c"
#undef main

static sdaux_t matrix;
char result[81];
static int count, printed;

/* Only one fixed allocation is requested. Initial BSS is zero. */
void *calloc(size_t count, size_t size) {
    if (count != 1 || size != sizeof(matrix)) __builtin_trap();
    return &matrix;
}

int puts(const char *s) {
    memcpy(result, s, sizeof(result));
    ++printed;
    return 0;
}

void benchmark(void) {
    static sdaux_t *aux;
    if (!aux) aux = sd_genmat();
    printed = 0;
    count = sd_solve(aux, (const char *)input_data);
}

int verify(void) {
    if (printed != 1 || count != 1) return 0;
    unsigned mask[27] = {0};
    for (int i = 0; i < 81; ++i) {
        if ((input_data[i] != '.' && input_data[i] != result[i]) ||
            result[i] < '1' || result[i] > '9') return 0;
        unsigned bit = 1u << (result[i] - '1');
        mask[i/9] |= bit;
        mask[9 + i%9] |= bit;
        mask[18 + i/27*3 + i%9/3] |= bit;
    }
    for (int i = 0; i < 27; ++i)
        if (mask[i] != 511u) return 0;
    return 1;
}
