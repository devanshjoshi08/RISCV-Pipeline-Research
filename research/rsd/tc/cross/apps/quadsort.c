#include "fixture.h"
extern void quadsort_swap32(void *,void *,size_t,size_t,int (*)(const void *,const void *));
BUFFER int answer[N],temporary[N];
static int by_file(const void *l,const void *r) {
    return (int)input[*(const int *)l]-(int)input[*(const int *)r];
}
void benchmark(void) {
    for(int i=0;i<N;i++) answer[i]=i;
    quadsort_swap32(answer,temporary,N,N,by_file);
}
int verify(void) {
    for(int i=0;i<N;i++)
        if(answer[i]!=(expected[2*i]+256*expected[2*i+1])) return 0;
    return 1;
}
