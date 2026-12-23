#!/usr/bin/env python3
from score import *
import statistics as s
def report(file):
    d=defaultdict(dict)
    for row in csv.DictReader((here/file).open()):
        model=row.pop('model');name=row.pop('name');suite=row.pop('suite')
        d[name][model]={key:int(value) for key,value in row.items()}
    prev=defaultdict(dict)
    for row in csv.DictReader((here.parent/'aliases/choices.csv').open()):
        if row['suite']=='graph':
            prev[row['name']][row['map'],row['policy']]=int(row['cycles'])
    aggregate=defaultdict(lambda:defaultdict(list))
    scan={n:q for n,k,q in rows('scan.csv')}
    for n,y in d.items():
        q=scan[n]
        assert y['base']['wrong']==q['wrong'] and y['base']['pair_wrong']==q['miss']+q['miss2']
        assert y['base']['line_wrong']==q['inside']
        if n in prev:
            for method,alias,kind in [('raw','raw','tage'),('base','full','tage'),('next','full','next'),('perfect','full','oraclebranch')]:
                assert y[method]['cycles']==prev[n][alias,kind],(n,method,y[method]['cycles'],prev[n][alias,kind])
        k=group(n,'graph')
        if k in ('Ligra','GAP','other_GMS'):continue
        def ratio(a,b):return 100*(y[a]['cycles']/y[b]['cycles']-1)
        z=dict(alias=ratio('base','raw'),next=ratio('base','next'),ideal=ratio('base','perfect'),pair=ratio('base','pair'),inside=ratio('base','line'),delay=ratio('base','delay'),trigger=ratio('base','trigger'),pair_next=ratio('next','pair_next'),delay_next=ratio('next','delay_next'),trigger_next=ratio('next','trigger_next'))
        for key,value in z.items():aggregate[k][key].append(value)
        print(n,' '.join(f'{t}={v:.2f}' for t,v in z.items()))
    for k,stats in aggregate.items():print('mean',k,' '.join(f'{t}={s.mean(v):.2f}' for t,v in stats.items()))
if __name__=='__main__':report('bounds.csv')
