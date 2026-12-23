import csv,sys
from collections import defaultdict,Counter
from pathlib import Path

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('data')
def read(stem):
 for row in csv.DictReader(open(root/f'ann.{stem}.csv')):
    v={k:int(x) for k,x in row.items()}
    yield (v['ef'],v['slots'],v['query']),v
for name,causal in [('S','bounded'),('F','blocked')]:
 b=dict(read('barrier'+name));rows=dict(read('row'+name))
 assert set(b)==set(rows)
 agg=defaultdict(Counter)
 for k,r in rows.items():
    assert all(r[x]==b[k][x]for x in set(b[k])&set(r))
    agg[k[:2]].update(r);agg[k[:2]]['n']+=1
 controls=defaultdict(Counter)
 for k,r in read(causal):
    x=rows[k]
    if name=='S':
       mode=r['mode']
       if not mode: continue
       param=r['probe']*2+r['highfirst']
       ordered=not r['probe']
    else:
       if r['rank']!=0: continue
       mode=r['lazy']+1
       param=r['grain']
       ordered=param==1
    assert r['lines']>=x['mandatory'] and r['rounds']>=x['ideal']
    if ordered: assert r['rounds']>=x['row']
    if mode==1: assert r['lines']>=b[k]['cluster'] and r['rounds']>=b[k]['eager']
    controls[k[:2]+(mode,ordered,param)].update(r)
 print(name,'ef slots| oracle_parallel row_lb naive long | causal_row eager deferred | causal_any eager deferred')
 for k,v in sorted(agg.items()):
    def best(mode,s):
       a=[r['rounds']for h,r in controls.items()if h[:2]==k and h[2]==mode and (not s or h[3])]
       return f'{min(a)/v["n"]:.1f}'if a else '-'
    print(*k,'|',*(f'{v[x]/v["n"]:.1f}'for x in ('ideal','row','naive','longrow')),'|',*(best(m,True)for m in [1,2]),'|',*(best(m,False)for m in [1,2]))
