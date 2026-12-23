#include "bridge.hh"
#include <cassert>
#include <cstdio>
static void receive(void* c,const Byte*b,size_t n,Header*h){
    assert(n==64 && get_reserved(h)==11 && b[0]==77);
    ++*static_cast<int*>(c);
}
int main(){
    Byte payload[64]={77};int n=0;
    prepare_log(32,96*32);
    assert(poll_one(0,receive,&n)==0);
    for(int i=0;i<32;i++)
        assert(offer_frame(payload,64,[](void*,Byte*,size_t)->int64_t{return 11;},nullptr)==32+96*(i+1));
    for(int j=0;j<2;j++)for(int i=0;i<32;i++)assert(poll_one(j,receive,&n)==1);
    assert(n==64);
    verify_log(32+96*32,2);
    puts("64 deliveries across two subscribers verified");
}
