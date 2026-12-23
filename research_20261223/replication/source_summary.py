from pathlib import Path
import csv,statistics
root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'bank_sources.csv').open()))
orig={(r['stage'],r['trace'],r['policy']):r for r in csv.DictReader((root/'banks.csv').open())}
for r in rows:
    b=orig[r['stage'],r['trace'],(''if r['layout']=='mod'else'warm_')+r['layout']]
    assert (r['loads'],r['eligible'])==(b['loads'],b['eligible'])
    assert int(r['raw'])>=int(b['set_loss'])
    assert int(r['data_ready'])<=int(r['full_cover'])<=int(r['merged'])<=int(r['eligible'])
def rate(r,v):return 1000*int(r[v])/int(r['loads'])
def f(x):return round(x,2)
for s in dict.fromkeys(r['stage']for r in rows):
    g={k:[r for r in rows if r['stage']==s and r['layout']==k]for k in ('mod','linear','skew')}
    print(s,'group mean /1k loads, full/data/merge/long',*[f(statistics.mean(rate(r,v)for r in g['mod']))for v in ['full_cover','data_ready','merged','lat13']])
    print('losses/1k modulo linear skew   wins/skew, median over linear')
    for v in ['raw','single_blind','single_pred','single_full','ready_full','merge_full','long_full']:
        a,b,c=([rate(r,v)for r in g[k]]for k in g)
        gain=[x-y for x,y in zip(b,c)]
        print(v,*[f(statistics.mean(u))for u in [a,b,c]],sum(x>0 for x in gain),f(statistics.median(gain)))
