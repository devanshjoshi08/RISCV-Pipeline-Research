// Bind only the real offer and image_poll hot paths. No live driver,
// allocation commands, file-backed transport, rollover or external traffic.
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <assert.h>
#include "aeronc.h"
#include "aeron_publication.h"
#include "aeron_image.h"
#include "aeron_log_buffer.h"

_Static_assert(AERON_DATA_HEADER_LENGTH==32 && AERON_LOGBUFFER_FRAME_ALIGNMENT==32,"frame assumptions");
enum { SHIFT=19, CAP=1<<SHIFT };
static _Alignas(16384) uint8_t storage[CAP];
static _Alignas(128) aeron_publication_t out;
static _Alignas(128) aeron_logbuffer_metadata_t meta;
static _Alignas(128) aeron_log_buffer_t log_buf;
static _Alignas(128) int64_t limit=CAP;
typedef struct { _Alignas(128) aeron_image_t image; _Alignas(128) int64_t pos; } Reader;
static Reader readers[2];

// Unreachable errors in the pinned API must fail the experiment.
void aeron_err_set(int code,const char*fn,const char*file,int line,const char*fmt,...){
    fprintf(stderr,"aeron error %d %s %s %d %s\n",code,fn,file,line,fmt);abort();
}
void aeron_err_append(const char*fn,const char*file,int line,const char*fmt,...){
    fprintf(stderr,"aeron failure %s %s %d %s\n",fn,file,line,fmt);abort();
}
void prepare_log(size_t offset,size_t bytes){
    assert(!(offset%32)&&offset+bytes<CAP);
    memset(storage+offset,0,bytes);
    memset(&out,0,sizeof(out));memset(&meta,0,sizeof(meta));memset(&log_buf,0,sizeof(log_buf));
    log_buf.mapped_raw_log.term_buffers[0].addr=storage;
    log_buf.mapped_raw_log.term_buffers[0].length=CAP;
    log_buf.mapped_raw_log.term_length=CAP;
    meta.term_tail_counters[0]=(int64_t)offset;
    meta.term_length=CAP;meta.initial_term_id=0;meta.is_connected=true;
    out.log_buffer=&log_buf;out.log_meta_data=&meta;out.position_limit=&limit;
    out.stream_id=3;out.session_id=7;out.initial_term_id=0;
    out.position_bits_to_shift=SHIFT;out.max_possible_position=(int64_t)1<<50;
    out.max_payload_length=1376;out.max_message_length=CAP/8;
    for(int i=0;i<2;i++){
        Reader*r=&readers[i];memset(r,0,sizeof(*r));
        r->pos=offset;r->image.session_id=7;
        r->image.term_length_mask=CAP-1;r->image.position_bits_to_shift=SHIFT;
        r->image.metadata=&meta;r->image.log_buffer=&log_buf;r->image.subscriber_position=&r->pos;
    }
}
int64_t offer_frame(const uint8_t*buf,size_t bytes,aeron_reserved_value_supplier_t supplier,void*context){
    return aeron_publication_offer(&out,buf,bytes,supplier,context);
}
int poll_one(int reader,aeron_fragment_handler_t method,void*context){
    return aeron_image_poll(&readers[reader].image,method,context,1);
}
int64_t get_reserved(aeron_header_t*h){return h->frame->reserved_value;}
void verify_log(int64_t expected,int followers){
    assert(meta.term_tail_counters[0]==expected);
    for(int i=0;i<followers;i++)assert(readers[i].pos==expected);
}
