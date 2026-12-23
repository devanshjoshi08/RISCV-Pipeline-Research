// Independently check a candidate 8x8 pixel-block transform against observed
// registers and every 128-bit output. Scalar arithmetic, no NEON intrinsics.
// Expected dataflow derived from the SATD helper cited in checkpoint.md.
#include "../../frontier/trace.hh"
#include <array>
#include <bit>
#include <iostream>
#include <algorithm>
using namespace std;
using V=array<uint16_t,8>;
struct Step{
    enum Kind{Trn16,Butterfly,Trn32,Abs,Max,Return}op;
    int a,b,d,parity;
};
static Step shape(int pos){
    int j=pos%8, odd=j%2, even=j-odd;
    if(pos<8)return {Step::Trn16,16+even,17+even,j,odd};
    if(pos<16)return {Step::Butterfly,even,even+1,16+j,odd};
    if(pos<24){
        int p=(j&4)+(j>>1&1);
        return {Step::Trn32,16+p,18+p,p+2*odd,odd};
    }
    if(pos<32)return {Step::Abs,j,-1,j,0};
    if(pos<36){
        int p=(j&1)+2*(j&2);
        return {Step::Max,p,p+2,j,0};
    }
    return {Step::Return,0,0,0,0};
}
static V eval(Step t,V a,V b){
    V y{};
    for(int i=0;i<8;i++){
        if(t.op==Step::Abs)y[i]=uint16_t(abs(int(bit_cast<int16_t>(a[i]))));
        else if(t.op==Step::Max)y[i]=max(a[i],b[i]);
        else if(t.op==Step::Butterfly)y[i]=t.parity?uint16_t(a[i]-b[i]):uint16_t(a[i]+b[i]);
        else{
            int chunk=t.op==Step::Trn16?1:2;
            int pair=i/(2*chunk);
            int src=pair*2*chunk+t.parity*chunk+(i%chunk);
            y[i]=((i/chunk)&1?b:a)[src];
        }
    }
    return y;
}
int main(int argc,char**argv){
    assert(argc==3);
    Source f(argv[1]);Rec r;Val v[Regs]{};bool seen[Regs]{};
    constexpr U base=0xffff7fbebd4c;
    int step=-1,entries=0,done=0,orphan=0,n=0;
    int badPC=0,badShape=0,badValue=0,unknown=0,values=0,affected=0;
    int status[37]{};
    while(f.read(r)){
        n++;
        if(r.pc==base){
            assert(step==-1);step=0;entries++;
        }
        if(step!=-1){
            auto t=shape(step);
            if(r.pc!=base+4*step)badPC++;
            if(step==36){
                badShape+=r.kind!=11||r.nin!=1||r.in[0]!=30||r.nout!=0;
                done++;
            }else{
                int a=t.a+32,b=t.b+32,d=t.d+32;
                bool ok=r.kind==6&&r.nin==(t.b==-1?1:2)&&r.in[0]==a&&
                         (t.b==-1||r.in[1]==b)&&r.nout==1&&r.out[0]==d;
                badShape+=!ok;
                if(!seen[a]||(t.b!=-1&&!seen[b]))unknown++;
                else{
                    V raw=eval(t,bit_cast<V>(v[a]),bit_cast<V>(v[b]));
                    bool same=bit_cast<Val>(raw)==r.v[0];
                    badValue+=!same;status[step]+=!same;values++;
                    affected+=a==d||b==d;
                }
            }
            if(++step==37)step=-1;
        }else if(r.pc>base&&r.pc<=base+4*36)orphan++;
        for(int j=0;j<r.nout;j++){v[r.out[j]]=r.v[j];seen[r.out[j]]=true;}
    }
    assert(n==2400000);
    cout<<"name,entries,complete,orphan,pc_errors,shape_errors,tested,missing,value_errors,repeated_destination\n";
    cout<<argv[2]<<","<<entries<<","<<done<<","<<orphan<<","<<badPC<<","<<badShape<<","<<values<<","<<unknown<<","<<badValue<<","<<affected<<"\n";
    for(int i=0;i<36;i++)if(status[i])cerr<<i<<" errors="<<status[i]<<"\n";
}
