#!/usr/bin/env python3
import pathlib,sys,csv,collections
base=pathlib.Path(__file__).resolve().parent
def group(s,n):
    if s=='graph':return n.split('-')[0]
    if s=='server':return 'converted' if n in ['charlie','delta','merced','whiskey'] else 'gem5'
    return s
if __name__=='__main__':
    gs=collections.defaultdict(collections.Counter);cases=collections.defaultdict(list)
    for r in csv.DictReader(open(base/(sys.argv[1] if len(sys.argv)>1 else 'audit.csv'))):
        s=r.pop('suite');n=r.pop('name');q={k:int(v) for k,v in r.items()}
        gs[group(s,n)].update(q);cases[group(s,n)].append((n,q))
    for k,v in gs.items():
        print(k,len(cases[k]),'sources_subgroups',sum(q['subids']>0 for n,q in cases[k]),'subops/KI',round(v['subops']*1000/v['n'],3),'RIP%',round(100*v['rip']/max(1,v['branches']),2),'hi_IP%',round(100*v['top']/v['n'],2))
        for p in ['ea','cond']:
            print(' ',p,*[v[f'{p}_{x}'] for x in ['tested','changed','stable','bad','explained','exclusive']],'rotated',round(v[p+'_rotated_sum']/15),'cases',sum(q[p+'_explained']>0 for n,q in cases[k]))
            print('    top',[(n,q[p+'_bad'],q[p+'_explained']) for n,q in sorted(cases[k],key=lambda a:-a[1][p+'_bad'])[:3] if q[p+'_bad']])
