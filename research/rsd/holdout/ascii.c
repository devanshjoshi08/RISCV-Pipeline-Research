/* Freestanding ASCII operations used by the SLRE string matcher. */
#include <string.h>
#include <ctype.h>

size_t strlen(const char *s) {
    size_t n = 0;
    while (s[n]) ++n;
    return n;
}

char *strchr(const char *s, int ch) {
    for (;;) {
        if (*s == (char)ch) return (char *)s;
        if (!*s) return NULL;
        ++s;
    }
}

int tolower(int c) { return c >= 'A' && c <= 'Z' ? c + ('a' - 'A') : c; }
int isdigit(int c) { return c >= '0' && c <= '9'; }
int isspace(int c) { return c == ' ' || (c >= '\t' && c <= '\r'); }
int isxdigit(int c) {
    return isdigit(c) || (tolower(c) >= 'a' && tolower(c) <= 'f');
}
