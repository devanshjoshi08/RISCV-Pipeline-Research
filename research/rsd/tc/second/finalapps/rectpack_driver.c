#include "stb_rect_pack.h"
#include "fixture.h"
static stbrp_node nodes[256];
static stbrp_rect rects[COUNT];
static int ok;
int answer[2*COUNT];
void benchmark(void) {
    stbrp_context ctx;
    stbrp_init_target(&ctx,256,512,nodes,256);
    for(int i=0;i<COUNT;i++) {
        rects[i].id=i;
        rects[i].w=dimensions[2*i];
        rects[i].h=dimensions[2*i+1];
    }
    ok=stbrp_pack_rects(&ctx,rects,COUNT);
    for(int i=0;i<COUNT;i++) {
        if (!rects[i].was_packed || rects[i].id!=i) ok=0;
        answer[2*i]=rects[i].x;
        answer[2*i+1]=rects[i].y;
    }
}
int verify(void) { return ok && !memcmp(answer,expected,sizeof answer); }
