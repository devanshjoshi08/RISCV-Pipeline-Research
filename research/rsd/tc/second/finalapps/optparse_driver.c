#include "optparse.h"
#include "fixture.h"
static const struct optparse_long formats[]={
    {"output",'o',OPTPARSE_REQUIRED},
    {"quiet",'q',OPTPARSE_NONE},
    {"verbose",'v',OPTPARSE_NONE},
    {NULL,0,0}
};
unsigned char answer[sizeof expected];
static size_t out;
static int ok;
static int record(const char *s) {
    do { if(out>=sizeof answer) return 0; answer[out++]=*s; } while(*s++);
    return 1;
}
void benchmark(void) {
    out=0; ok=0;
    for(int i=0;i<COUNT;i++) {
        struct optparse parser;
        char *args[9];
        memcpy(args,argv_list[i],sizeof args);
        optparse_init(&parser,args);
        int c;
        while ((c=optparse_long(&parser,formats,NULL))!=-1) {
            if (c=='?' || out>=sizeof answer) return;
            answer[out++]=c;
            if (parser.optarg && !record(parser.optarg)) return;
        }
        char *arg;
        while ((arg=optparse_arg(&parser))) if(!record(arg)) return;
    }
    ok=out==sizeof answer;
}
int verify(void) { return ok && !memcmp(answer,expected,sizeof answer); }
