#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include <unicorn/unicorn.h>
#include <unicorn/arm64.h>
using U=uint64_t;
using I=int64_t;
struct Transfer{
    U addr,pc;
    int n,bytes;
    bool write;
};
struct Shape {
    int m,n,k,mr,nr,nc,order,offset,ashift=0,cshift=0;
};
struct Replay {
    static constexpr U CODE=0x101100000ULL,STOP=CODE+0xff0;
    static constexpr U A=0x112340000ULL,W=0x212340000ULL,C=0x312340000ULL,SP=0x412340000ULL,PARAM=0x512340000ULL;
    int instructions=0,callbacks=0;U pc=0;
    std::vector<Transfer> events;
    std::array<U,5> bytes{};
    uc_engine* uc=nullptr;
    static int part(U addr){
        auto region=int(addr>>32)-1;
        if(region<0||region>4)throw std::runtime_error("out-of-region access");
        return region;
    }
    static void on_code(uc_engine*,uint64_t address,uint32_t,void *ctx){
        auto&r=*static_cast<Replay*>(ctx);r.pc=address;r.instructions++;
    }
    static void on_mem(uc_engine*,uc_mem_type type,uint64_t address,int size,int64_t,void*ctx){
        auto&r=*static_cast<Replay*>(ctx);
        r.bytes[part(address)]+=size;r.callbacks++;
        bool write=type==UC_MEM_WRITE;
        if(!r.events.empty()){
            auto&e=r.events.back();
            if(e.n==r.instructions&&e.write==write&&e.addr+e.bytes==address){e.bytes+=size;return;}
        }
        r.events.push_back({address,r.pc,r.instructions,size,write});
    }
    static void ok(uc_err s){
        if(s!=UC_ERR_OK)throw std::runtime_error(std::string("Unicorn: ")+uc_strerror(s));
    }
    void reg(int i,U value){ok(uc_reg_write(uc,i,&value));}
    void region(U base,U size){ok(uc_mem_map(uc,base,(size+4095)&~4095ULL,UC_PROT_ALL));}
    void run(const Shape&s){
        if(s.m<=0||s.n<=0||s.k<=0||s.m%s.mr||s.n%s.nc||s.nc%s.nr||s.ashift<0||s.offset<0||s.cshift<0)throw std::invalid_argument("invalid shape");
        std::string path="build/kernel_"+std::to_string(s.mr)+"x"+std::to_string(s.nr)+"_"+std::to_string(s.order)+".bin";
        std::ifstream f(path,std::ios::binary|std::ios::ate);if(!f)throw std::runtime_error(path);
        std::vector<char> text(f.tellg());f.seekg(0);f.read(text.data(),text.size());
        if(text.size()>STOP-CODE)throw std::runtime_error("code size");
        std::vector<float>a(s.m*s.k),b((s.k+1)*s.n),c(s.m*s.n),gold(c.size());
        for(int i=0;i<s.m;i++)for(int k=0;k<s.k;k++)a[i*s.k+k]=1+(i+2*k)%3;
        for(int j=0;j<s.n;j++){
            int at=(j/s.nr)*s.nr*(s.k+1)+j%s.nr;
            b[at]=j%7;
            for(int k=0;k<s.k;k++)b[at+(k+1)*s.nr]=1+(j+3*k)%5;
            for(int i=0;i<s.m;i++){
                int truth=j%7;
                for(int k=0;k<s.k;k++)truth+=(1+(i+2*k)%3)*(1+(j+3*k)%5);
                gold[i*s.n+j]=float(truth);
            }
        }
        float minmax[]={-1e9f,1e9f};
        ok(uc_open(UC_ARCH_ARM64,UC_MODE_ARM,&uc));
        region(CODE,4096);region(SP,65536);region(PARAM,4096);
        region(A,s.ashift+4*a.size()+256);region(W,s.offset+4*b.size()+256);region(C,s.cshift+4*c.size()+256);
        ok(uc_mem_write(uc,CODE,text.data(),text.size()));
        ok(uc_mem_write(uc,A+s.ashift,a.data(),4*a.size()));
        ok(uc_mem_write(uc,W+s.offset,b.data(),4*b.size()));
        ok(uc_mem_write(uc,PARAM,minmax,sizeof(minmax)));
        U args[]={U(s.m/s.mr),U(s.n/s.nc),U(4*s.k),A+s.ashift,W+s.offset,C+s.cshift,PARAM,U(s.nc)};
        for(int i=0;i<8;i++)reg(UC_ARM64_REG_X0+i,args[i]);
        reg(UC_ARM64_REG_SP,SP+32768);reg(UC_ARM64_REG_LR,STOP);
        uc_hook h1,h2;
        ok(uc_hook_add(uc,&h1,UC_HOOK_CODE,(void*)on_code,this,1,0));
        ok(uc_hook_add(uc,&h2,UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,(void*)on_mem,this,1,0));
        events.reserve(200000);
        ok(uc_emu_start(uc,CODE,STOP,0,0));
        ok(uc_mem_read(uc,C+s.cshift,c.data(),4*c.size()));
        if(c!=gold){
            for(int i=0;i<c.size();i++)if(c[i]!=gold[i]){
                std::cerr<<"element "<<i<<" got "<<c[i]<<" expected "<<gold[i]<<"\n";break;
            }
            throw std::runtime_error("numerical disagreement");
        }
        if(bytes[0]!=4ULL*s.m*s.k*(s.n/s.nr)||bytes[1]!=4ULL*(s.k+1)*s.n*(s.m/s.mr)||bytes[2]!=4ULL*s.m*s.n)
            throw std::runtime_error("memory transfer accounting");
    }
    ~Replay(){if(uc)uc_close(uc);}
};
