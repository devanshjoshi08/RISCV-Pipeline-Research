#include <arm_neon.h>
#include <unordered_map>
static unordered_map<const float*,vector<__fp16>> compressed;
static bool narrow=false;
template<int R,int Streams>static void pack16(const float *__restrict x,const __fp16 *__restrict w,float *__restrict y,int width,int d){
    for(int j=0;j<d;j+=16*Streams){
        float32x4_t z[Streams][R][4]{};
        const __fp16 *src=w+j*width;
        for(int k=0;k<width;k++,src+=16){
            #pragma clang loop unroll(full)
            for(int s=0;s<Streams;s++){
                auto v=src+s*16*width;
                float16x8_t u=vld1q_f16(v),m=vld1q_f16(v+8);
                float32x4_t a=vcvt_f32_f16(vget_low_f16(u)),b=vcvt_high_f32_f16(u),c=vcvt_f32_f16(vget_low_f16(m)),e=vcvt_high_f32_f16(m);
                #pragma clang loop unroll(full)
                for(int i=0;i<R;i++){
                    float t=x[i*width+k];
                    z[s][i][0]=vfmaq_n_f32(z[s][i][0],a,t);
                    z[s][i][1]=vfmaq_n_f32(z[s][i][1],b,t);
                    z[s][i][2]=vfmaq_n_f32(z[s][i][2],c,t);
                    z[s][i][3]=vfmaq_n_f32(z[s][i][3],e,t);
                }
            }
        }
        for(int s=0;s<Streams;s++)for(int i=0;i<R;i++)for(int a=0;a<4;a++)vst1q_f32(y+i*d+j+s*16+4*a,z[s][i][a]);
    }
}
static Vec project(const Vec&x,const Vec&w,int width=D){
    int n=x.size()/width,d=w.size()/width;
    Vec y(n*d);
    if(!narrow)cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasNoTrans,n,d,width,1,x.data(),width,w.data(),d,0,y.data(),d);
    else{
        auto data=compressed.at(w.data()).data();
        for(int i=0;i<n;){
            auto a=x.data()+i*width;auto b=y.data()+i*d;
            if(n-i==6){pack16<6,1>(a,data,b,width,d);i+=6;}
            else if(n-i>=4){pack16<4,1>(a,data,b,width,d);i+=4;}
            else if(n-i>=2){pack16<2,2>(a,data,b,width,d);i+=2;}
            else{pack16<1,4>(a,data,b,width,d);i++;}
        }
    }
    return y;
}
