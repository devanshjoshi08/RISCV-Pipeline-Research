#include "fixture.h"
#include <fannkuch.c>

long answer;
static unsigned next;
static int pool[3][COUNT];
void *calloc(size_t n,size_t size) {
    if (next>=3 || n!=COUNT || size!=sizeof(int)) __builtin_trap();
    return memset(pool[next++],0,sizeof pool[0]);
}
int printf(const char *format, ...) { (void)format; return 0; }
static long (*volatile run_perms)(int) = fannkuch;
void benchmark(void) { next=0; answer=run_perms(COUNT); }
int verify(void) { return next==3 && answer==EXPECTED; }
