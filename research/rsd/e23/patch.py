"""Run fixed specializations of E23 at the same registered lookup boundary as E22."""
from pathlib import Path
art=Path(__file__).resolve().parents[1]
def change(path,old,new,n=1):
    f=Path(path);s=f.read_text()
    assert s.count(old)==n,(path,old)
    f.write_text(s.replace(old,new))
f='FetchUnit/Gshare.sv'
change(f,'    function automatic BranchGlobalHistoryPath advance(',
       (art/'synthesis/phase.svh').read_text()+'\n    function automatic BranchGlobalHistoryPath advance(')
change(f,'        if (historyMode==30) return {h[28:0],y};','''        case (historyMode)
          8: return phase_next(h,y,10,5,2,1);
          9: return phase_next(h,y,10,6,2,1);
          30: return {h[28:0],y};
          31: return phase_next(h,y,30,22,2,1);
          32: return phase_next(h,y,30,22,2,3);
          33: return phase_next(h,y,30,22,1,1);
          34: return phase_next(h,y,30,22,2,2);
          default: ;
        endcase''')
change(f,'assert(historyMode==30 ||','assert(historyMode>=30 ||',2)
change(f,'                    assert(useTagged==1 && serviceMode==1 && jumpMode==2 && hybridMode==0);','''                    assert(useTagged==1 && serviceMode==1 && jumpMode==2 && hybridMode==0);
                    if (historyMode>=30) assert(tableMode==1 || tableMode>=4);''')
# Four signed tables, matching the existing GEHL dimensions and threshold.
s=Path('models.hpp').read_text().split('struct Gehl {')[1].split('#endif')[0]
s='struct WideGehl {'+s.replace('history) & 1023u','history) & 0x3fffffffu').replace('((h & 1u) << 7)','((h & 3u) << 6)').replace('((h & 7u) << 3)','(h & 255u)').replace('h ^ ((h >> 8) << 4)','h ^ (h >> 8) ^ (h >> 16) ^ (h >> 24)')
assert '0x3fffffffu' in s and '(h >> 24)' in s
Path('wide.hpp').write_text(s)
change('direction.cpp','static Gehl gehl;', '#include "wide.hpp"\nstatic WideGehl wide;\nstatic Gehl gehl;')
change('direction.cpp','    ++reads;', '''    ++reads;
    if(m==7)return wide.predict(p,h);''')
change('direction.cpp','    ++calls;', '''    ++calls;
    if(m==7)wide.train(p,h,y);''')
