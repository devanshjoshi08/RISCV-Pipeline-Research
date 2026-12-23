import os,sys,subprocess,csv,statistics,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def produce(path):
   cases=list(csv.DictReader(open(path)))
   return ''.join(f"{int(r['region']=='measure')} {r['ident']} {r['payload']} {r['tag']}\n" for r in cases)
def score(path):
   g=collections.defaultdict(dict);s=collections.defaultdict(set)
   for x in csv.DictReader(open(path)):
      r={k:int(v)for k,v in x.items()}
      g[r['mode'],r['clear'],r['route']][r['rep']]=r['ns']/(r['items']*r['reps'])
      s[r['items']].add(r['sum'])
   assert all(len(v)==1 for v in s.values())and len(s)==2
   print(path.name)
   for m in range(4):
     for c in range(2):
        v=[g[m,c,q] for q in range(3)];assert all(len(x)==21 for x in v)
        paired=statistics.quantiles([v[0][i]/v[2][i]for i in v[0]],n=4)
        print(m,c,*[f'{x:.3f}' for x in [*(statistics.median(t.values())for t in v),*paired]])
if sys.argv[1]=='build':
   subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','wait/replay.cc','-o','.build/caller_replay'],check=True)
elif sys.argv[1]=='score':
   for f in sys.argv[2:]:score(Path(f))
else:
   stream=produce(sys.argv[2])
   for seed in sys.argv[3:]:
       path=Path(sys.argv[1])/f'm5_stream_{seed}.csv'
       with path.open('w')as out:
          subprocess.run(['.build/caller_replay',seed],input=stream,text=True,stdout=out,check=True)
       score(path)
