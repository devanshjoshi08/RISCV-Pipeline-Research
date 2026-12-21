// Two trace layouts. Emit a compact, transient call/return stream to stdout.
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
using U=uint64_t;
static unsigned char data[192000001];
static size_t n=0,end=0;
static unsigned get(){assert(n<end);return data[n++];}
static U u64(size_t p){U t; assert(p+8<=end); memcpy(&t,data+p,8);return t;}
static U word(){auto t=u64(n);n+=8;return t;}
static void skip(unsigned cnt){n+=cnt;assert(n<=end);}
static bool has(size_t p,unsigned cnt,int x){
    for(size_t j=p;j<p+cnt;++j) if(data[j]==x)return true;
    return false;
}
static void emit(unsigned i,bool call,U pc,U key,U target){
    U event[4]={U(2*i+call),pc,key,target};
    assert(fwrite(event,sizeof event,1,stdout)==1);
}
int main(int argc,char **argv){
    assert(argc==2);
    end=fread(data,1,sizeof data,stdin);
    assert(end>0 && end<sizeof data && feof(stdin));
    unsigned cond=0,anomaly=0;
    if(!strcmp(argv[1],"x86")){
        assert(end==192000000);
        for(size_t p=0;p<end;p+=64){
            assert(data[p+8]<2&&data[p+9]<2);
            if(!has(p+10,2,26)) continue;
            bool wrsp=has(p+10,2,6),sp=has(p+12,4,6),ip=has(p+12,4,26);
            bool condlike=false;
            for(unsigned k=12;k<16;++k) if(data[p+k]&&data[p+k]!=6&&data[p+k]!=26)condlike=true;
            cond+=ip&&!sp&&!wrsp&&condlike;
            if(!wrsp||!sp||(ip&&has(p+12,4,25)))continue;
            if(!data[p+8]||!data[p+9])anomaly++;
            unsigned count=0;
            U slot=0;
            for(unsigned k=ip?16:32;k<(ip?32:64);k+=8){
                U a=u64(p+k);
                if(a){slot=a;count++;}
            }
            emit(p/64+1,ip,u64(p),count==1?slot:0,p+64<end?u64(p+64):0);
        }
    }else{
        assert(!strcmp(argv[1],"cbp"));
        unsigned i=0;
        U verify=0;
        while(n<end){
            ++i;
            U pc=word(),dest=0;
            if(verify && verify!=pc)anomaly++;
            verify=0;
            assert((pc&3)==0);
            unsigned op=get();
            assert(op<=11&&op!=8);
            cond+=(op==3);
            if(op==1||op==2)skip(op==1?10:11);
            if((op>=3&&op<=5)||op>=9){
                unsigned taken=get();
                assert(taken<=1&&(op==3||taken));
                if(taken)dest=word();
            }
            if(op>=9){
                bool call=op!=11;
                assert(dest&&!(dest&3));
                verify=dest;
                emit(i,call,pc,call?pc+4:dest,dest);
            }
            skip(get());
            unsigned out=get();
            size_t pos=n;
            skip(out);
            for(unsigned j=0;j<out;++j){
                unsigned reg=data[pos+j]; assert(reg<=65);
                skip((reg>=32&&reg<64)?16:8);
            }
        }
        assert(i==2400000);
    }
    fprintf(stderr,"%u %u\n",cond,anomaly);
}
