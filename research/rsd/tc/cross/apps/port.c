#include <ctype.h>
#include <errno.h>
int errno;
int isalpha(int c) { return (unsigned)((c|32)-'a')<26; }
int isalnum(int c) { return isalpha(c)||isdigit(c); }
size_t strnlen(const char *s,size_t n) { size_t i=0; while(i<n&&s[i]) i++; return i; }
int strncmp(const char *a,const char *b,size_t n) {
    while(n--) {
        unsigned x=(unsigned char)*a++, y=(unsigned char)*b++;
        if(x!=y||!x) return (int)x-(int)y;
    }
    return 0;
}
int strcmp(const char *a,const char *b) { return strncmp(a,b,(size_t)-1); }
char *strstr(const char *s,const char *t) {
    size_t n=strlen(t);
    if(!n) return (char *)s;
    while(*s) {
        if(!strncmp(s,t,n)) return (char *)s;
        ++s;
    }
    return NULL;
}
size_t strspn(const char *s,const char *allowed) {
    size_t i=0; while(s[i]&&strchr(allowed,s[i])) ++i; return i;
}
void *memmove(void *dst,const void *src,size_t n) {
    unsigned char *d=dst;
    const unsigned char *s=src;
    if((uintptr_t)src<(uintptr_t)dst) {
        while(n) { --n; d[n]=s[n]; }
    } else for(size_t i=0;i<n;i++) d[i]=s[i];
    return dst;
}
/* The lockfile uses quoted strings in all arrays. Unexpected conversions
   are fatal. No diagnostic is required from the parser on its error path. */
long long strtoll(const char *s,char **e,int b) { __builtin_trap(); }
double strtod(const char *s,char **e) { __builtin_trap(); }
int snprintf(char *s,size_t n,const char *fmt,...) {
    if(n) *s=0;
    return -1;
}
