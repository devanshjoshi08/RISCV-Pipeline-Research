#include "trace26.hh"
struct ByteLog {
    U valid=0,laststore=0;
    B bytes[64]{};
};
int main(int argc,char**argv){
    assert(argc>=3);
    int total=argc>3?atoi(argv[3]):1800000;
    U loads=0,stores=0,scalar=0,ptr=0,addrwrong=0,stbytes=0,ldbytes=0,priorst=0,priorld=0,stbad=0,ldbad=0,zero=0,stzero=0,sczero=0,ptrzero=0,widths=0,badwidth=0,multi=0,pa=0,badpc=0,scalar8=0;
    std::unordered_map<U,ByteLog> mem;
    U lastpc=0;
    iterate26(argv[1],total,[&](const auto &v,int n){
        auto examine=[&](bool store,U addr,U physical,int size,const B*data){
            if((size==0)!=(addr==0)) addrwrong++;
            if(!addr)return;
            if(store)stores++;else loads++;
            if(physical)pa++;
            if(!size||size>64){badwidth++;return;}
            if(!store && (size&(size-1)))widths++;
            bool z=true;
            for(int i=0;i<size;i++){
                U a=addr+i,off=a&63,bit=1ULL<<off;
                auto &line=mem[a>>6];
                z&=data[i]==0;
                if(store){line.laststore|=bit;stbytes++;}
                else{
                    ldbytes++;
                    if(line.valid&bit){
                        bool mismatch=line.bytes[off]!=data[i];
                        if(line.laststore&bit){priorst++; stbad+=mismatch;}
                        else {priorld++;ldbad+=mismatch;}
                    }
                    line.laststore&=~bit;
                }
                line.valid|=bit;line.bytes[off]=data[i];
            }
            if(store)stzero+=z; else zero+=z;
        };
        for(int i=0;i<4;i++) examine(false,v.r.rd[i],v.rpa[i],v.rs[i],v.rv[i]);
        for(int i=0;i<2;i++) examine(true,v.r.wr[i],v.wpa[i],v.ws[i],v.wv[i]);
        multi+=bool(v.r.rd[1]); badpc+=lastpc==v.r.ip; lastpc=v.r.ip;
        if(!v.scalar()) return;
        U x=v.value();
        scalar++;sczero+=!x;
        if(v.rs[0]==8){
            scalar8++;ptrzero+=!x;
            if(x>65535 && x<1ULL<<48) ptr++;
        }
    });
    std::cout<<"program,n,loads,stores,scalar,scalar8,ptr_like,addr_width_mismatch,badwidth,oddwidth,multiread,same_pc,pa,stbytes,ldbytes,afterstore,afterload,stbyte_disagree,ldbyte_disagree,zeros,zero_stores,zero_scalar,zero_scalar8\n";
    std::cout<<argv[2]<<","<<total;
    for(U v:{loads,stores,scalar,scalar8,ptr,addrwrong,badwidth,widths,multi,badpc,pa,stbytes,ldbytes,priorst,priorld,stbad,ldbad,zero,stzero,sczero,ptrzero})std::cout<<","<<v;
    std::cout<<"\n";
}
