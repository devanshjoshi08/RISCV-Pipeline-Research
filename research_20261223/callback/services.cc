#include "ops.hh"
static inline const Entry& find(const Table&t,V key){return t.row[key&(K-1)];}
void omit(const Table&t,V key,V*out,V*){auto &e=find(t,key);if(e.tag==key)*out=e.payload;}
void write(const Table&t,V key,V*out,V*){auto &e=find(t,key);*out=e.tag==key?e.payload:0;}
void route(const Table&t,V key,V*out,V*other){auto &e=find(t,key);*(e.tag==key?out:other)=e.payload;}
void skip(const Table&t,V key,V*const*slots,V*){auto &e=find(t,key);if(e.tag==key)*slots[0]=e.payload;}
void fill(const Table&t,V key,V*const*slots,V*){auto &e=find(t,key);*slots[0]=e.tag==key?e.payload:0;}
void indirect(const Table&t,V key,V*const*slots,V*){auto &e=find(t,key);*slots[e.tag!=key]=e.payload;}
V value(const Table&t,V key){auto &e=find(t,key);return e.tag==key?e.payload:0;}
