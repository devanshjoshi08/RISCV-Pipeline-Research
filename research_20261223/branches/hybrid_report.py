import csv,sys
from collections import Counter,defaultdict
from tiles_report import byfile as tiles
from pag_report import byfile as pag
from pathlib import Path
def aggregate(paths):
 d=defaultdict(Counter)
 names=defaultdict(dict)
 for p in paths:
  ds=Path(p).stem.split('-',2)[-1]
  taps=Path('tiles-C1-%s.csv'%ds)
  controls=Path('pag-C1-%s.csv'%ds)
  t=tiles(taps) if taps.exists() else {}
  o=pag(controls) if controls.exists() else {}
  for row in csv.DictReader(open(p)):
   name,m,closed=map(row.pop,['name','model','closed'])
   r=Counter({k:int(v) for k,v in row.items()})
   r['net']=r['wins']-r['losses'];r['tile']=r['tile_wins']-r['tile_losses']
   if name in t:
    b=t[name]['any',0]
    assert b['branches']==r['branches'],(b,r)
    if 'hybrid-C2-' in str(p) and closed=='0':
      assert b['misses']==r['misses']
      if m=='either':assert (b['wins'],b['losses'])==(r['wins'],r['losses'])
      if m=='P4' and o:
       s=o['p32u4096','1'][name]
       assert (s['wins'],s['losses'])==(r['wins'],r['losses'])
    r['net']+=b['misses']-r['misses'];r['baseline']=b['misses']
   else:r['baseline']=r['misses']
   r['pos']=r['net']>0;r['neg']=r['net']<0
   d[m,closed].update(r);names[m,closed][p,name]=r
 for (m,c),r in d.items():
  print('%10s %s +%d/-%d net %+d/%d (%+.2f%%) tile %+d R %d+%d W %d+%d'%(m,c,r['pos'],r['neg'],r['net'],r['baseline'],r['net']*100/max(1,r['baseline']),r['tile'],r['tile_reads'],r['pag_reads'],r['tile_writes'],r['pag_writes']))
 return d,names
if __name__=='__main__':aggregate(sys.argv[1:])
