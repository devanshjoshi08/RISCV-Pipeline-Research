import csv,statistics as stat,sys,collections
def parse(f):
  for r in csv.DictReader(open(f)):
    for k in r:r[k]=int(r[k]) if k not in ('stage','trace') else r[k]
    yield r
base={(r['stage'],r['trace']):r['cycles'] for r in parse('data/writecheck.sp1.csv') if r['mode']==2}
groups=collections.defaultdict(dict)
for r in parse(sys.argv[1]):
  s,i,m,l,a=(r[k] for k in ('stage','trace','scope','limit','alu'))
  if not any((m,l,a)):assert base[s,i]==r['all']
  groups[s,m,l][i,a]=r
for (s,m,l),g in groups.items():
  rows=[v for (i,a),v in g.items() if a==0]
  totals={k:sum(r[k] for r in rows) for k in ('eligible','rmw','allrmw','excluded','bad','unique','earlier','required','changed','obliged')}
  print(s,m,l,len(rows),totals)
  results=collections.defaultdict(list)
  for r in rows:
    i=r['trace']
    for a in ([0,1] if not l else [0]):
       v=g[i,a]
       for key in ['all','worst','best']:
          results[key+str(a)].append((100*(1-v[key]/r['all']),i))
  for k,vals in results.items():
    if k=='all0':continue
    print(' ',k,round(stat.mean(p for p,_ in vals),3),*[f'{p:.3f}%({i})' for p,i in (min(vals),max(vals))])
  if m==2 and not l:
      for j,r in enumerate(rows):print('  ',r['trace'],r['eligible'],r['unique'],r['bad'],*(round(results[k][j][0],3) for k in ['worst0','best0','all1','worst1','best1']))
