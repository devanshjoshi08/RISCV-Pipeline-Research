#define SLAB_TEST
#include "access.cc"
int main(){
 heading();string name;int len;
 while(cin>>name>>len){
    auto src=loadbytes(name,len*2);
    int rows=128,cols=17408;assert(rows*cols==len);
    vector<uint8_t> srcE(len);
    for(int i=0;i<len;i++)srcE[i]=((src[2*i+1]&127)<<1)|(src[2*i]>>7);
    vector<int> shift(cols);
    for(int j=0;j<cols;j++){
        int sum=0;for(int r=0;r<16;r++)sum+=srcE[r*cols+j];
        shift[j]=sum<119*16?3:0;
    }
    for(int pat:{1,16,64,128,0,-1}){
        int skip=pat<=0?16:0, stripe=max(1,pat);
        n=cols*(rows-skip);
        vector<uint8_t> e(n);
        for(int i=0;i<n;i++){
            int slot=i%(stripe*cols),r=skip+(i/(stripe*cols))*stripe+slot%stripe,j=slot/stripe;
            int z=pat<0?shift[j]:0;
            e[i]=(srcE[r*cols+j]+z)&255;
            assert(((e[i]-z)&255)==srcE[r*cols+j]);
        }
        key=name+"."+to_string(pat);
        direct(e);pools(e,3);pools(e,4);
    }
 }
}
