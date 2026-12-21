#include "fixture.h"
int answer;
static int ok;
int source_main(int,char **);
int atoi(const char *s) { return s[0]=='1' && s[1]==0; }
int printf(const char *fmt,...) {
    va_list ap;
    va_start(ap,fmt);
    answer=va_arg(ap,int);
    va_end(ap);
    return 0;
}
void benchmark(void) {
    char *args[]={"sieve","1",NULL};
    ok=source_main(2,args)==0;
}
int verify(void) { return ok && answer==EXPECTED; }
