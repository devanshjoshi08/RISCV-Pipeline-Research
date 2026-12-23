from pathlib import Path
from statistics import mean
import csv
here=Path(__file__).resolve().parent
for suite in ['cbp','cbp_extra']:
    def read(alias):
        with (here/f'{alias}_{suite}.csv').open()as f:
            return [{k:v if k in ('name','mode','type','pc','families')else int(v)for k,v in r.items()}for r in csv.DictReader(f)]
    q=read('fit');base={r['name']:r for r in q if r['mode']=='ref'}
    sites=[r for r in read('sites')if r['valid']]
    fast={r['name']:r for r in read('fast')if r['mode']=='ref'}
    for name,r in base.items():
        assert r['cycles']==fast[name]['cycles'] and r['errors']==fast[name]['errors']
    print(suite,len(sites),'sites')
    for k in ('valid','possible','errors','firstErr','branchErr','viaOld','viaData','applyOld','applyData'):
        print(k,sum(r[k]for r in sites))
    for k in ('Old','Data'):
        err=[r for r in sites if r['via'+k]!=r['correct'+k]]
        print(k,'disagree',sum(r['via'+k]-r['correct'+k]for r in err),[r['name']for r in err])
    for m in ['old','data','both','cost','plus','first','full']:
        gains=[(100*(1-r['cycles']/base[r['name']]['cycles']),r['name'])for r in q if r['mode']==m]
        if gains:print(m,round(mean(a for a,b in gains),6),sorted(gains)[-3:])
