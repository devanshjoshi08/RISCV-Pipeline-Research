import csv,sys,itertools
print(' '*17, ' '.join(f'{k:>7}' for k in ('LRU','protect','line','lineq','linex','pcc','pccq','pccx','span','spanx','ring','tiny','trigger')))
for key,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:(r['name'],r['kb'])):
 a,b=key
 if b!=sys.argv[2]:continue
 rows={r['mode']:r for r in items}
 def val(k,f):return int(rows[k][f])*1e3/int(rows[k]['n'])
 def cost(k):return sum(val(k,f) for f in ['read','write'])
 if abs(cost('ring')-cost('lru'))<1:continue
 print(f'{a[:17]:17s}',*(f'{cost(k):7.1f}' for k in rows if k!='mru16'))
