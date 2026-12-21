#include "compat.h"
int isprint(int c) { return c >= 32 && c <= 126; }

/* Only nonnegative, base-10, in-range NMEA fields and decimal map keys. */
long strtol(const char *p, char **e, int base) {
    long value = 0;
    if (base != 10 || !isdigit(*p)) __builtin_trap();
    while (isdigit(*p)) value = value*10 + *p++ - '0';
    if (e) *e = (char*)p;
    return value;
}
