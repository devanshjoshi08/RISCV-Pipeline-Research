import csv,sys
from collections import defaultdict
for path in sys.argv[1:]:
 d=defaultdict(dict)
 for r in csv.DictReader(open(path)):
    if r['pc']!='0':continue
    name=(r['name'],int(r['commit']));value=round(100*(int(r['earned'])-int(r['lost'])-8*int(r['breaks']))/int(r['cycles']),3)
    d[name][r['mode']]=value
 print(path)
 print('sample retire signal issue young age17 age25 age28 age40 age67 L1 LLC')
 for n,v in d.items():print(*n,*v.values())
for path in ('exact/signal.csv','exact/signal_other.csv'):
 rows=[{k:(v if k=='name' else int(v)) for k,v in r.items() if k!='key'} for r in csv.DictReader(open(path)) if r['key']=='history' and r['policy']=='1' and r['stage']=='17']
 for skip in [False,True]:
    q=[r for r in rows if not skip or r['name'] not in ('int_1_0','int_2_0')]
    vals={k:sum(v[k] for v in q) for k in rows[0] if k!='name'}
    print(path,skip,vals['fix'],vals['breaks'],(vals['earned']-vals['lost']-8*vals['breaks'])/vals['cycles']*100)
