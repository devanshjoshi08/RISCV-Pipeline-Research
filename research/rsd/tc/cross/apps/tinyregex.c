#include "fixture.h"
#include "re.h"
BUFFER unsigned char answer[sizeof(expected)];
static unsigned produced;
void benchmark(void) {
    const char *pat=(const char *)queries;
    for(int j=0;j<Q;j++,pat+=strlen(pat)+1) {
        re_t compiled=re_compile(pat);
        if(!compiled) return;
        const char *row=(const char *)input;
        for(int i=0;i<N;i++,row+=strlen(row)+1) {
            int length;
            int off=re_matchp(compiled,row,&length);
            if(off < -1 || off >= 255 || (off>=0 && (unsigned)length>=255)) return;
            answer[produced++]=(unsigned char)off;
            answer[produced++]=off<0 ? 0 : length;
        }
    }
}
int verify(void) {
    return produced==sizeof(answer) && !memcmp(answer,expected,sizeof(answer));
}
