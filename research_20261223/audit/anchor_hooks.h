// Optional PC-selected diagnosis. Snapshot at prediction, append actuals on
// execution. Never feed these labels into predictions. No tracing when disabled.
struct Snapshot {
 U fetch=0,n=0,m=0;
 unsigned r1=66,r2=66;
 int polarity=0;
 std::array<Cell,4> cand{};
};
inline U current=0;
inline std::array<Snapshot,size> snapshot;
inline bool focus(U pc){
 static const char *str=std::getenv("ANCHOR_WATCH");
 if(!str)return false;
 static std::vector<U> pcs;
 if(pcs.empty()){
   while(*str){
     char *end=nullptr;pcs.push_back(strtoull(str,&end,0));if(end==str)std::abort();
     str=end;if(*str==',')str++;
   }
 }
 return std::find(pcs.begin(),pcs.end(),pc)!=pcs.end();
}
inline void at_query(const Dynamic&q,const Hist&h){
 if(!focus(q.pc))return;
 auto &s=snapshot[q.seq%size];
 s=Snapshot{};s.fetch=current;s.n=h.latest.n;s.m=h.previous.n;s.polarity=h.orient;
 auto &v=h.latest.delta;
 if(!s.n||v.kind!=2)return;
 s.r1=v.r1;s.r2=v.r2;
 s.cand={read(ren[s.r1]),read(ren[s.r2]),arch[s.r1],arch[s.r2]};
}
inline void labeled(const Dynamic&q,U when,bool actual,const Delta&d){
 if(!focus(q.pc))return;
 auto &s=snapshot[q.seq%size];
 std::printf("\nAOBS");
 auto add=[](U v){std::printf(" %llu",(unsigned long long)v);};
 for(U v:{q.pc,q.macro,q.ordinal,s.fetch,when,s.n,s.m})add(v);
 for(int v:{int(q.base),int(q.idiom),int(q.under),int(actual),s.polarity,int(s.r1),int(s.r2)})std::printf(" %d",v);
 for(auto &c:s.cand)for(U v:{U(c.ready&&c.when+lag<=s.fetch),c.pc,c.macro,c.when,c.value})add(v);
 for(U v:{U(d.kind),U(d.r1),U(d.r2),d.x,d.y,d.px,d.py,d.mx,d.my,d.tx,d.ty})add(v);
 std::puts("");
}
