"""Inject an independently learned countdown anchored to the current register map."""
from cbp_probe import replace_one as sub
variants='rat fresh armed frozen rfile combined'.split()
extra=['roi_fetch','roi_cycles']
def patch(p):
    s=p.read_text()
    for key,expr in [
    ('SIGN,SELECT,NUM','SIGN,SELECT,RAT,FRESH,ARMED,FROZEN,RFILE,COMBINED,NUM'),
    (' Delta delta{};\n};',' Delta delta{};\n U when=0;\n};'),
    (' U dist=0;', ' U dist=0,rank=0;'),
    (' int orient=0,clue[3]{},utility=0;', ' int orient=0,clue[3]{},utility=0;\n U boundary=0; int role[2]{},worth=0;'),
    (' Guess learning;', ' Guess learning; U rank; Guess anchor;'),
    ('inline Est predict_from(','''inline U now=0,start=0;
inline bool ready(const Cell&c){return c.ready&&c.when+lag<=now;}
inline void rank_test(Est&a,const Hist&h,U n){
 if(!h.boundary||n<=h.boundary)return;
 a.rank=n-h.boundary;
 auto &d=h.latest.delta;
 if(a.rank>255||mag(h.orient)<5||d.kind!=2||std::max(h.role[0],h.role[1])<5||std::min(h.role[0],h.role[1])>=5)return;
 unsigned idx=h.role[0]>h.role[1]?d.r2:d.r1;
 if(idx>=32)return;
 auto test=[&](Variant v,U bound){
    if(a.rank<=bound&&bound<=255)a.guess[v]={true,(a.rank==bound)==(h.orient>0)};
 };
 auto c=read(ren[idx]);
 if(ready(c))test(RAT,c.value);
 if(ready(arch[idx]))test(RFILE,arch[idx].value);
 test(FROZEN,h.role[0]>h.role[1]?d.y:d.x);
 if(h.latest.n<=h.boundary)a.guess[FRESH]=a.guess[RAT];
 if(h.worth>=2)a.guess[ARMED]=a.guess[RAT];
}
inline Est predict_from('''),
    (' auto &h=r->h[stage];',''' auto &h=r->h[stage];
 if(p.d.kind==2){
   if(p.d.x==p.d.y)h.boundary=std::max(h.boundary,p.n);
   else if(p.rank){
      adjust(h.role[0],p.d.x==p.rank);
      adjust(h.role[1],p.d.y==p.rank);
   }
 }
 if(p.anchor.valid&&p.anchor.taken!=p.base)adjust(h.worth,p.anchor.taken==p.taken);'''),
    (' if(!piece)macro++;',' if(!piece)macro++;\n now=cycle;if(!piece&&macro==400001)start=cycle;'),
    (' for(int i=0;i<STAGES;i++)q.guess[i]=predict_from(r.h[i],q.ordinal);',''' for(int i=0;i<STAGES;i++){
    auto &a=q.guess[i];a=predict_from(r.h[i],q.ordinal);
    rank_test(a,r.h[i],q.ordinal);
    a.guess[COMBINED]=a.guess[ARMED].valid?a.guess[ARMED]:a.guess[SELECT];
 }'''),
    ('q.guess[stage].guess[BOUNDED]});','q.guess[stage].guess[BOUNDED],q.guess[stage].rank,q.guess[stage].guess[RAT]});'),
    ('*q.d={true,*e.dst_reg_value,result};','*q.d={true,*e.dst_reg_value,result,cycle};'),
    ('arch[r]={true,*e.dst_reg_value,result};','arch[r]={true,*e.dst_reg_value,result,cycle};'),
    ('DBASE %llu %llu %llu %llu %llu\\n','DBASE %llu %llu %llu %llu %llu %llu %llu\\n'),
    ('(unsigned long long)dropped);','(unsigned long long)dropped,(unsigned long long)start,(unsigned long long)(cycles-start));')
    ]:s=sub(s,key,expr)
    p.write_text(s)
