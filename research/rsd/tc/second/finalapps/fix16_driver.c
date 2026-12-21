#include "fix16.h"
#include "fixture.h"
int32_t answer[2*COUNT];
void benchmark(void) {
    for(int i=0;i<2*COUNT;i+=2) {
        answer[i]=fix16_mul(samples[i],samples[i+1]);
        answer[i+1]=fix16_div(samples[i],samples[i+1]);
    }
}
int verify(void) { return !memcmp(answer,expected,sizeof answer); }
