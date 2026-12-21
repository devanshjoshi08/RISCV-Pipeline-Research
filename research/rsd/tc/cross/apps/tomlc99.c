#include "fixture.h"
#include "toml.h"
/* A bounded freestanding allocator. Keep adjacent free blocks coalesced.
   No reference data influences allocation or traversal order. */
typedef struct node {
    struct node *next;
    unsigned bytes;
} node;
#define HEAP_BYTES (78u*1024)
static BUFFER unsigned char pool[HEAP_BYTES];
static node *head;
static int exhausted;
void *malloc(size_t n) {
    unsigned need=(n+sizeof(node)+7)&~7U;
    for(node **link=&head;*link;link=&(*link)->next) {
        node *p=*link;
        if(p->bytes<need) continue;
        if(p->bytes>=need+2*sizeof(node)) {
            node *tail=(node *)((unsigned char *)p+need);
            tail->next=p->next;
            tail->bytes=p->bytes-need;
            p->next=tail;
            p->bytes=need;
        }
        *link=p->next;
        return p+1;
    }
    exhausted=1;
    return NULL;
}
static void join(node *a,node *b) {
    if(a && b && (unsigned char *)a+a->bytes==(unsigned char *)b) {
        a->bytes+=b->bytes;
        a->next=b->next;
    }
}
void free(void *v) {
    if(!v) return;
    node *p=(node *)v-1,*prev=NULL;
    node **link=&head;
    while(*link && (uintptr_t)*link<(uintptr_t)p) {
        prev=*link;
        link=&prev->next;
    }
    p->next=*link;
    *link=p;
    join(p,p->next);
    join(prev,p);
}
BUFFER unsigned char answer[sizeof(expected)];
static unsigned used;
static int ok;
static void value(const char *s) {
    if(!s) s="";
    do {
        if(used<sizeof(answer)) answer[used]=*s;
        ++used;
    } while(*s++);
}
void benchmark(void) {
    head=(node *)pool;
    head->next=NULL;
    head->bytes=sizeof(pool);
    char err[64];
    toml_table_t *root=toml_parse((char *)input,err,sizeof(err));
    if(!root || toml_table_nkval(root)!=1 || toml_table_narr(root)!=1 ||
       toml_table_ntab(root)) return;
    value(toml_raw_in(root,"version"));
    const toml_array_t *entries=toml_array_in(root,"package");
    if(!entries || toml_array_nelem(entries)!=N) return;
    for(int i=0;i<N;i++) {
        const toml_table_t *t=toml_table_at(entries,i);
        if(!t || toml_table_ntab(t)) return;
        const char *source=toml_raw_in(t,"source"),*checksum=toml_raw_in(t,"checksum");
        if(toml_table_nkval(t)!=2+!!source+!!checksum) return;
        value(toml_raw_in(t,"name"));
        value(toml_raw_in(t,"version"));
        value(source);
        value(checksum);
        const toml_array_t *deps=toml_array_in(t,"dependencies");
        if(toml_table_narr(t)!=!!deps) return;
        if(deps) for(int j=0;j<toml_array_nelem(deps);j++) value(toml_raw_at(deps,j));
        value(NULL);
    }
    toml_free(root);
    ok=head==(node *)pool && head->bytes==sizeof(pool) && !head->next;
}
int verify(void) {
    return ok && !exhausted && used==sizeof(answer) && !memcmp(answer,expected,used);
}
