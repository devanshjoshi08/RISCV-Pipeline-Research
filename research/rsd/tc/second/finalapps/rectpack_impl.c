/* Fixture order implements both required sorts. Check both contracts. */
static void sorted(void *v,int n,size_t size,int (*cmp)(const void *,const void *)) {
    unsigned char *p=v;
    for(int i=1;i<n;i++,p+=size) if (cmp(p,p+size)>0) __builtin_trap();
}
#define STBRP_SORT sorted
#define STB_RECT_PACK_IMPLEMENTATION
#include "stb_rect_pack.h"
