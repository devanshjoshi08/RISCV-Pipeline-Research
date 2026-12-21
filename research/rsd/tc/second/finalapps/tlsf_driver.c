#include "tlsf.h"
#include "fixture.h"

static _Alignas(8) unsigned char pool[16384];
static int ok;
size_t answer[COUNT];
int printf(const char *fmt,...) { (void)fmt; __builtin_trap(); }
void benchmark(void) {
    void *p[24]={0};
    unsigned len[24]={0},mark[24]={0};
    tlsf_t heap=tlsf_create_with_pool(pool,sizeof pool);
    ok=0;
    if (!heap) return;
    for (int i=0;i<COUNT;i++) {
        unsigned s=slots[i], n=lengths[i];
        if (p[s]) {
            unsigned char *old=p[s];
            if (old[0]!=mark[s] || old[len[s]-1]!=mark[s]) return;
            if (i%3==0) {
                tlsf_free(heap,p[s]);
                p[s]=NULL;
            }
        }
        unsigned char *q=p[s] ? tlsf_realloc(heap,p[s],n) : tlsf_malloc(heap,n);
        if (!q || tlsf_block_size(q)<n || ((uintptr_t)q&3)) return;
        if (p[s] && (q[0]!=mark[s] || (n>=len[s] && q[len[s]-1]!=mark[s]))) return;
        mark[s]=1+(i%251);
        q[0]=q[n-1]=mark[s];
        p[s]=q; len[s]=n;
        answer[i]=tlsf_block_size(q);
    }
    for(int s=0;s<24;s++) if (p[s]) {
        unsigned char *q=p[s];
        if (q[0]!=mark[s] || q[len[s]-1]!=mark[s]) return;
        tlsf_free(heap,q);
    }
    ok=!tlsf_check(heap) && !tlsf_check_pool(tlsf_get_pool(heap));
}
int verify(void) {
    if (!ok) return 0;
    for(int i=0;i<COUNT;i++) if (answer[i]<lengths[i] || (answer[i]&3)) return 0;
    return 1;
}
