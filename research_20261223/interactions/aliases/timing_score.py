#!/usr/bin/env python3
import statistics as s,sys,csv,collections,pathlib,math
from audit_score import group
base=pathlib.Path(__file__).resolve().parent
def read(path):
    suites=collections.defaultdict(lambda:collections.defaultdict(dict))
    for r in csv.DictReader(open(path)):
        w,n,m=r.pop('suite'),r.pop('name'),r.pop('mode')
        suites[group(w,n)][n][m]={k:int(v) for k,v in r.items()}
    return suites
def effect(y):
    b,r,f=y['byte'],y['raw'],y['full']
    return dict(operand=b['changed']*100/max(1,b['operands']),reads=b['load_changed']*100/max(1,b['loads']),dep=b['diff_wrong']*100/max(1,b['wrong']),
        cycles=(b['cycles']/r['cycles']-1)*100,ideal=(b['perfect']/r['perfect']-1)*100,hits=(b['l1']/r['l1']-1)*100,coarse=(f['cycles']/b['cycles']-1)*100,
        brcost=(b['cycles']/b['perfect']-r['cycles']/r['perfect'])*100,misscost=(b['cycles']/b['l1']-r['cycles']/r['l1'])*100)
if __name__=='__main__':
 for path in sys.argv[1:] or ['timing.csv']:
    suites=read(base/path)
    for k,q in suites.items():
        assert all(len(y)==4 for y in q.values())
        assert all(len({x['wrong'] for x in y.values()})==1 for y in q.values())
        if k=='spec26':assert all(all(y['raw']==x for x in y.values()) for y in q.values())
        print(k,len(q),'mispreds',sum(x['raw']['wrong'] for x in q.values()),'changed',sum(x['byte']['diff_wrong'] for x in q.values()))
        rows=collections.defaultdict(list)
        for n,x in q.items():rows[n.split('-')[0] if k=='spec17' else n].append(effect(x))
        agg={n:{key:s.mean(y[key] for y in r) for key in r[0]} for n,r in rows.items()}
        means={key:round(s.mean(y[key] for y in agg.values()),3) for key in next(iter(agg.values()))}
        print('  program means',means)
        print('  >5% abs',sum(abs(y['cycles'])>5 for y in agg.values()),'median',round(s.median(y['cycles'] for y in agg.values()),3),'max',[(n,round(y['cycles'],2)) for n,y in sorted(agg.items(),key=lambda p:-abs(p[1]['cycles']))[:4]])
