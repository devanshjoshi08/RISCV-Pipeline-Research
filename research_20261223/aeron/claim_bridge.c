#include "bridge.c"
// Real try_claim+commit. The term has already been cleared.
// The two variants differ only in where the single redundant zero lands.
int64_t claim_frame(const uint8_t*buffer,size_t relative,aeron_reserved_value_supplier_t supplier){
    aeron_buffer_claim_t c;
    int64_t end=aeron_publication_try_claim(&out,96,&c);
    assert(end>0&&c.length==96);
    memcpy(c.data,buffer,64);
    __asm__ volatile("str xzr,[%0]"::"r"(c.data+relative):"memory");
    if(supplier){
       aeron_data_header_t *h=(aeron_data_header_t*)c.frame_header;
       h->reserved_value=supplier(NULL,c.frame_header,128);
    }
    int ok=aeron_buffer_claim_commit(&c);
    assert(ok==0);
    return end;
}
