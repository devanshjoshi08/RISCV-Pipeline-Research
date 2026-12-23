"""Alternative two- or three-level BIM prior keyed by BTB physical slot.
A 3-bit counter per slot at up to 16K entries fits inside the upstream BIM.
Use every second original prediction bit so no two slots share hysteresis.
"""
def adapt(src,d):
    header=(d.parent/'hidden_source'/'seznec_cbp2025.h').read_text()
    needle='BI = PC & ((1 << LOGB) - 1);'
    assert header.count(needle)==1
    header=header.replace(needle,'BI = ht::slot_bias>=0 ? (ht::slot<<HYSTSHIFT) : PC & ((1 << LOGB) - 1);')
    (d/'seznec_cbp2025.h').write_text(header)
    (d/'LICENSE').write_bytes((d.parent/'hidden_source'/'LICENSE').read_bytes())
    edits=[
      ('#include "hidden_route.h"','#include "hidden_route.h"\nnamespace ht {inline int slot_bias=-1,slot;}'),
      (' u64 way[4]{};bool observed',' int ids[4]={0,1,2,3},slot; u64 way[4]{};bool observed'),
      ('   prior=hit&&observed[i];','   slot=ids[hit?i:3];prior=hit&&observed[i];'),
      ('way[i]=way[i-1];observed[i]', 'way[i]=way[i-1];ids[i]=ids[i-1];observed[i]'),
      ('way[0]=pc;observed[0]', 'way[0]=pc;ids[0]=slot;observed[0]'),
      ('observed,lifetime;};','observed,lifetime;int slot;};'),
      ('lifetime.count(e.pc)!=0});','lifetime.count(e.pc)!=0,4*int(&set-btb.data())+set.slot});'),
      ('#include "hidden_probe.h"', '''static inline void restore(int bias){
   int i=ht::slot<<HYSTSHIFT;assert(i>=0&&i<(1<<LOGB));
   btable[i].pred=bias>=0;btable[ht::slot].hyst=bias>=0?bias:-1-bias;
 }
#include "hidden_probe.h"'''),
      ('    bool hidden=!e.hit&&!e.tk;', '''    bool hidden=!e.hit&&!e.tk;
    ht::slot=e.slot;
    // Older conditional updates drain first. If this recovered T has a
    // training event, its only base context before fill is weak NT.
    if(ht::slot_bias>=0&&!e.hit){assert(e.tk);restore(-1);}'''),
      ('       BI=(e.pc>>2)&((1u<<LOGB)-1);bp.getbim();bp.baseupdate(true);', '       BI=ht::slot_bias>=0?e.slot<<HYSTSHIFT:(e.pc>>2)&((1u<<LOGB)-1);bp.getbim();bp.baseupdate(true);'),
      ('        bool pred=false,bypass=false;', '        ht::slot=e.slot;bool pred=false,bypass=false;'),
      ('if(delay==0||(miss&&!fixed_drain)||(!e.hit&&e.tk))drain(INT_MAX-delay);', '''if(delay==0||(miss&&!fixed_drain)||(!e.hit&&e.tk))drain(INT_MAX-delay);
        if(ht::slot_bias>=0&&!e.hit&&e.tk){
           assert(q.empty());ht::slot=e.slot;restore(ht::slot_bias);
        }'''),
      ('assert(argc==15);ht::seed=', 'assert(argc==16);ht::slot_bias=atoi(argv[15]);ht::seed='),
      (' Front f(input,32,entries,atoi(argv[2])?2:0);',' assert(ht::slot_bias<0||entries<=(1<<(LOGB-HYSTSHIFT)));Front f(input,32,entries,atoi(argv[2])?2:0);'),
    ]
    for a,b in edits:
      assert src.count(a)==1,a
      src=src.replace(a,b)
    return src
