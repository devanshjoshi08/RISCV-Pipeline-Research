from collections import Counter,defaultdict
import csv,sys
from pathlib import Path
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('data')
def rows(stem):
 for row in csv.DictReader(open(base/f'ann.{stem}.csv')):
    yield {k:int(x)for k,x in row.items()}
for suffix,hold in [('F',32),('S',48)]:
 ref={(v['query'],v['slots']):v for v in rows('barrier'+suffix) if v['ef']==64}
 d=defaultdict(Counter); peaks=Counter()
 for r in rows('batch'+suffix):
    split=r['query']>=hold
    k=tuple(r[x]for x in ('ef','batch','slots','deferred','grain','adaptive'))+(split,)
    d[k].update(r);d[k]['n']+=1
    peaks[k]=max(peaks[k],r['peak'])
    if r['batch']==1 and r['ef']==64:
       tgt=ref[r['query'],r['slots']]
       assert all(r[x]==tgt[y] for x,y in [('needed','mandatory'),('group','cluster'),('full','full'),('fullrounds','fullrounds'),('epochs','pops')])
 print(suffix,'ef batch slots | full group needed epochs short | full eager deferred rounds(lines)@grain+fill pMAX %delta')
 for k in sorted({key[:3] for key in d}):
    meta=[]
    for lazy in (0,1):
       h=min((key for key in d if key[:4]==k+(lazy,) and not key[-1]),key=lambda t:(d[t]['rounds'],d[t]['lines'],t))
       g=h[:-1]+(True,);r=d[g];n=r['n']
       assert n==hold
       if not lazy:
          common=' '.join(f'{r[j]/n:.1f}' for j in ('full','group','needed','epochs','short'))
          first=r['fullrounds']/n
          root=r['rounds']
       meta.append(f"{r['rounds']/n:.1f}({r['lines']/n:.0f})@{g[4]}+{g[5]}p{peaks[g]}")
    print(*k,'|',common,'|',f'{first:.1f}',*meta,f"{100*(1-r['rounds']/root):+.1f}%")
