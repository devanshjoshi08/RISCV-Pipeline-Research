import sys,csv,statistics as stat,collections
def read(file):
  sets=collections.defaultdict(dict)
  for row in csv.DictReader(open(file)):
    for k in row:
       if k not in ('suite','name'):row[k]=int(row[k])
    sets[row['suite'],row['name']][row['mode']]=row
  return sets
def stats(vals):
  if not vals:return '-'
  return ' '.join(f'{x:.3f}' for x in (stat.mean(vals),stat.median(vals),min(vals),max(vals)))
if __name__=='__main__':
  groups=collections.defaultdict(list)
  for (suite,name),v in read(sys.argv[1]).items():
    if len(v)!=4:continue
    b,l,r,d=[v[k] for k in range(4)]
    if not d['loads']:continue
    assert len({row['loads'] for row in v.values()})==1
    parts=(100*(1-l['cycles']/b['cycles']),100*(1-d['cycles']/b['cycles']),100*(l['cycles']/d['cycles']-1),100*(r['cycles']/d['cycles']-1),100*l['over']/l['loads'],100*r['over']/r['loads'])
    groups[suite].append(parts)
    if max(abs(x) for x in parts[:4])>0.1:
       print(suite,name,d['ab8'],d['maxline'],b['cycles'],l['cycles'],d['cycles'],*(f'{x:.2f}' for x in parts))
  for suite,a in groups.items():
    print(suite,len(a))
    for k,s in zip(('block→local','block→∞','local/∞','backoff/∞','extra_attempts_local','extra_attempts_backoff'),zip(*a)):
       print('  ',k,stats(s))
