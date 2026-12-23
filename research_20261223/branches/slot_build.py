from pathlib import Path
def prepare(d):
 source=Path('hazard.h').read_text()
 source=source.replace('namespace haz {','#include "slots.h"\nnamespace haz {')
 source=source.replace(' Stat stats[5];',' Stat stats[5];slotlab::Trial slot;')
 source=source.replace('   auto&p=pending[e.id&511];assert','   slot.c.update(e);auto&p=pending[e.id&511];assert')
 source=source.replace('   if(broken)return;','   if(broken)return;slot.close(n,reached);')
 source=source.replace('      u64 PCBR=pc>>2;','      slot.c.snapshot(slot.v[i],pc,pred);u64 PCBR=pc>>2;')
 source=source.replace('      global+=ref!=e.tk;','      auto&z=slot.c.pending[e.id&511];z.id=e.id;z.valid=false;global+=ref!=e.tk;')
 source=source.replace('        auto&b=s[reached];','        z.valid=true;slot.v[reached].truth=e.tk;z.saved=slot.v[reached];auto&b=s[reached];')
 source=source.replace('close();for(int i=0;i<5;i++)','close();slot.dump(name);for(int i=0;i<5;i++)')
 import os
 if os.getenv('EARLY'):
    source=source.replace('#include "slots.h"', '#include "fast.h"\nnamespace slotlab{\nstruct Stats{'+Path('slots.h').read_text().split('struct Stats{')[1])
 elif os.getenv('LEGACY_SLOT'):
    early=Path('slots.h').read_text().replace('predTSC:(BIM>=0)','predTSC:BIMPRED').replace('(BIM>=0)==LongestMatchPred','BIMPRED==LongestMatchPred').replace('b==2?(abs(2*BIM+1)>>1):TAGECONF','b==2?BIMCONF:TAGECONF')
    source=source.replace('#include "slots.h"',early)
 (d/'arbitration.h').write_text(source)
