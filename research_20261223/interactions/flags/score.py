from pathlib import Path
from statistics import mean
import csv
here=Path(__file__).resolve().parent
for suite in ['cbp','cbp_extra']:
    def read(alias):
        with (here/f'{alias}_{suite}.csv').open()as f:
            return [{k:v if k in ('name','mode','type')else int(v)for k,v in r.items()}for r in csv.DictReader(f)]
    q=read('fast');base={r['name']:r for r in q if r['mode']=='ref'}
    items=read('gather')
    for r in items:assert base[r['name']]['mixed']==r['only']
    print(suite,'chain',sum(r['chain']for r in items),max(r['maxchain']for r in items))
    for k in ('mixed','affected','bad','data_late','cc_late','late','adjacent','errors'):
        print(k,round(mean(1000*r[k]/r['roi']for r in base.values()),6))
    for m in ['early','first','fold','flip']:
        gains=[(100*(1-r['cycles']/base[r['name']]['cycles']),r['name'])for r in q if r['mode']==m]
        print(m,round(mean(a for a,b in gains),6),sorted(gains)[-3:])
