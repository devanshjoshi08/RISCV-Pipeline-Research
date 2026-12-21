#ifndef CVA6_FREESTANDING_STRING_H
#define CVA6_FREESTANDING_STRING_H

#include <stddef.h>

void *memcpy(void *dst, const void *src, size_t count);
void *memmove(void *dst, const void *src, size_t count);
void *memset(void *dst, int value, size_t count);
int memcmp(const void *left, const void *right, size_t count);
size_t strlen(const char *s);

#endif
