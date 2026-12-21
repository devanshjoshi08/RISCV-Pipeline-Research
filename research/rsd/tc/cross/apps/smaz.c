#include "fixture.h"
#include "smaz.h"
BUFFER char answer[2*N], restored[N];
static int clen, ulen;
void benchmark(void) {
    clen=smaz_compress((char *)input,N,answer,sizeof(answer));
    if(clen>0 && (unsigned)clen<=sizeof(answer))
        ulen=smaz_decompress(answer,clen,restored,N);
}
int verify(void) {
    return clen==sizeof(expected) && ulen==N &&
        !memcmp(answer,expected,sizeof(expected)) && !memcmp(input,restored,N);
}
