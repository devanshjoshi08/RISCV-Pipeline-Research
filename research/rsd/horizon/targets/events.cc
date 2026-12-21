// Extract only CBP architectural classes 5 and 10 or RV32 non-return JALRs.
// little-endian host, data decompressed and digest checked by the caller
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cassert>
using U=uint64_t;
struct Reader {
    const unsigned char *p,*end;
    unsigned get(){assert(p<end);return *p++;}
    U word(){U v;assert(end-p>=8);memcpy(&v,p,8);p+=8;return v;}
    void skip(unsigned n){assert(end-p>=n);p+=n;}
};
static unsigned char bytes[160*1024*1024];
int main(int argc,char **argv){
    assert(argc==2);bool rv=!strcmp(argv[1],"rv");
    auto size=fread(bytes,1,sizeof bytes,stdin);
    assert(feof(stdin)&&size>0);
    Reader s{bytes,bytes+size};
    unsigned n=0,cond=0,ret=0,seen=0;
    U next=0;
    while(s.p<s.end){
        U pc=0,dest=0;bool event=false;
        n++;
        if(rv){
            assert(s.end-s.p>=24);
            uint32_t record[6];memcpy(record,s.p,sizeof record);s.skip(24);
            pc=record[0];dest=record[2];
            unsigned inst=record[1],f=record[5],rs1=inst>>15&31,rd=inst>>7&31;
            if(n!=1)assert(pc==next);
            next=dest;
            cond+=f&1;
            assert(bool(f&8)==((inst&127)==103));
            if(f&8){
                bool isret=rd==0&&(rs1==1||rs1==5)&&(inst>>20)==0;
                ret+=isret;event=!isret;
            }
        }else{
            pc=s.word();unsigned t=s.get();assert(t<=11&&t!=8);
            cond+=t==3;
            if(t==1||t==2)s.skip(t==1?10:11);
            if((t>=3&&t<=5)||t>=9){
                unsigned taken=s.get();assert(taken<=1&&(taken||t==3));
                if(taken)dest=s.word();
            }
            ret+=t==11;event=t==5||t==10;
            s.skip(s.get());
            unsigned out=s.get();
            assert(s.end-s.p>=out);auto loc=s.p;s.skip(out);
            for(unsigned i=0;i<out;i++){
                unsigned reg=loc[i];assert(reg<=65);
                s.skip((reg>=32&&reg<64)?16:8);
            }
        }
        if(event){
            seen++;
            printf("%u %llx %llx\n",n,(unsigned long long)pc,(unsigned long long)dest);
        }
    }
    fprintf(stderr,"%u %u %u %u\n",n,cond,seen,ret);
}
