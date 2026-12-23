#include <arm_neon.h>
template<int R>static void compact(const float *__restrict x,const float *__restrict w,float *__restrict y,int width,int d){
    for(int j=0;j<d;j+=16){
        float32x4_t z[R][4]{};
        const float *src=w+j*width;
        for(int k=0;k<width;k++,src+=16){
            float32x4_t a=vld1q_f32(src),b=vld1q_f32(src+4),c=vld1q_f32(src+8),e=vld1q_f32(src+12);
            #pragma clang loop unroll(full)
            for(int i=0;i<R;i++){
                float v=x[i*width+k];
                z[i][0]=vfmaq_n_f32(z[i][0],a,v); z[i][1]=vfmaq_n_f32(z[i][1],b,v);
                z[i][2]=vfmaq_n_f32(z[i][2],c,v); z[i][3]=vfmaq_n_f32(z[i][3],e,v);
            }
        }
        for(int i=0;i<R;i++)for(int a=0;a<4;a++)vst1q_f32(y+i*d+j+4*a,z[i][a]);
    }
}
static Vec project(const Vec&x,const Vec&w,int width=D){
    int n=x.size()/width,d=w.size()/width;
    Vec y(n*d);
    for(int i=0;i<n;){
        auto a=x.data()+i*width;auto b=y.data()+i*d;
        if(n-i==6){compact<6>(a,w.data(),b,width,d);i+=6;}
        else if(n-i>=4){compact<4>(a,w.data(),b,width,d);i+=4;}
        else if(n-i>=2){compact<2>(a,w.data(),b,width,d);i+=2;}
        else{compact<1>(a,w.data(),b,width,d);i++;}
    }
    return y;
}
