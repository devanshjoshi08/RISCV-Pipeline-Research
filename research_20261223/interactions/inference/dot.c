// Single-core, full-tile, row-major workload for ggml SIMD dot kernels.
// Source routines are included by build_dot.py using their original pinned blob IDs.
#include <stdint.h>
#include <stddef.h>
#include <arm_neon.h>
typedef __fp16 ggml_fp16_t;
typedef double ggml_float;
#define GGML_RESTRICT restrict
#define GGML_UNUSED(x) ((void)(x))
#define assert(x) ((void)0)
#define GGML_CPU_FP16_TO_FP32(x) ((float)(x))
#if HALF
typedef ggml_fp16_t elem;
#define DOT ggml_vec_dot_f16
#else
typedef float elem;
#define DOT ggml_vec_dot_f32
#endif
#include "dot_body.inc"
typedef struct {
    elem *a;
    elem *w;
    float *c;
    uint64_t m,n,k,mb,nb,kb;
} work;
void entry(const work *j){
    elem *a=j->a,*w=j->w;
    float *out=j->c;
    int m=j->m,n=j->n,k=j->k,mb=j->mb,nb=j->nb,kb=j->kb;
    float tmp[64];
    for(int ib=0;ib<m;ib+=mb){
        for(int jb=0;jb<n;jb+=nb){
            for(int step=0;step<k;step+=kb){
                for(int i=ib;i<ib+mb;i++){
                    for(int h=0;h<nb;h++){
                        DOT(kb,&tmp[h],0,w+(jb+h)*k+step,0,a+i*k+step,0,1);
                    }
                    float *dst=out+i*n+jb;
                    if(step==0)for(int h=0;h<nb;h++)dst[h]=tmp[h];
                    else for(int h=0;h<nb;h++)dst[h]+=tmp[h];
                }
            }
        }
    }
}
