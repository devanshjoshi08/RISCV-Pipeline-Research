#include "fixture.h"
extern unsigned char *stbi_load_from_memory(const unsigned char *,int,int *,int *,int *,int);
static BUFFER unsigned char context[18432];
BUFFER unsigned char answer[4*N];
static int calls,w,h,components;
static unsigned char *decoded;
void *malloc(size_t n) {
    ++calls;
    if(calls==1 && n<=sizeof(context)) return context;
    if(calls==2 && n==sizeof(answer)) return answer;
    return NULL;
}
void free(void *p) { (void)p; }
void benchmark(void) {
    decoded=stbi_load_from_memory(input,sizeof(input),&w,&h,&components,4);
}
int verify(void) {
    if(calls!=2 || decoded!=answer || w!=SIDE || h!=SIDE || components!=4) return 0;
    for(unsigned i=0;i<N;i++) {
        unsigned v=expected[i];
        const unsigned char *p=answer+4*i;
        if(p[0]!=v || p[1]!=v || p[2]!=v || p[3]!=255) return 0;
    }
    return 1;
}
