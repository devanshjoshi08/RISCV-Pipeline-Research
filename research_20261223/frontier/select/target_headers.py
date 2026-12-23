from pathlib import Path
import mpp_headers
s=Path('fixed.metal').read_text()
extra=s[s.index('template<int BM'):s.index('kernel void packRows')].replace('INNER','FF').replace('fixedTile','lowerTile').replace('MMA','MLP').replace('MMA','MLP').replace('MLP(tile','MLP(down')
(Path('cache')/'target.metal').write_text(s+Path('target.metal').read_text()+extra)
for d in [Path('cache'),Path('cache/qbuild')]:
 core=(d/'mppcore.hh').read_text().replace('@"fixed.metal"','@"cache/target.metal"')
 (d/'targetcore.hh').write_text(core+'\n'+Path('mpp.hh').read_text().split('#include "mppcore.hh"')[1])
