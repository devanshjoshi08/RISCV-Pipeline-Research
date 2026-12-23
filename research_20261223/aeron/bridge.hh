#include <cstdint>
#include <cstddef>
using Byte=uint8_t;
using U=uint64_t;
struct aeron_header_stct;
using Header=aeron_header_stct;
using Callback=void(*)(void*,const Byte*,size_t,Header*);
using Supplier=int64_t(*)(void*,Byte*,size_t);
extern "C" {
void prepare_log(size_t,size_t);
int64_t offer_frame(const Byte*,size_t,Supplier,void*);
int poll_one(int,Callback,void*);
int64_t get_reserved(Header*);
void verify_log(int64_t,int);
}
