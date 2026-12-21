#include "fixture.h"
int sqlite3_complete(const char *);
unsigned char answer[COUNT];
void benchmark(void) {
    for(int i=0;i<COUNT;i++) answer[i]=sqlite3_complete(queries[i]);
}
int verify(void) { return !memcmp(answer,expected,sizeof answer); }
