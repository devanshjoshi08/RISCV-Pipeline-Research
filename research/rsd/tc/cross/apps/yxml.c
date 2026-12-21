#include "fixture.h"
#include "yxml.h"
BUFFER unsigned char answer[sizeof(expected)];
static unsigned produced;
static int ok;
static void emit(unsigned char byte) {
    if(produced<sizeof(answer)) answer[produced]=byte;
    ++produced;
}
static void text(const char *s) { while(*s) emit(*s++); }
void benchmark(void) {
    yxml_t parser;
    char stack[512];
    yxml_init(&parser,stack,sizeof(stack));
    for(unsigned i=0;i<sizeof(input);i++) {
        int ev=yxml_parse(&parser,input[i]);
        switch(ev) {
        case YXML_OK: break;
        case YXML_ELEMSTART: emit(1); text(parser.elem); emit(0); break;
        case YXML_ELEMEND: emit(3); break;
        case YXML_ATTRSTART: emit(4); text(parser.attr); emit(0); break;
        case YXML_ATTREND: emit(0); break;
        case YXML_CONTENT:
        case YXML_ATTRVAL: text(parser.data); break;
        default: return;
        }
    }
    ok=yxml_eof(&parser)==YXML_OK;
}
int verify(void) {
    return ok && produced==sizeof(expected) && !memcmp(answer,expected,sizeof(expected));
}
