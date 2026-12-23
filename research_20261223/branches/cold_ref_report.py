from cold_report import *
def summary(label):
 r=load(Path('.').glob(f'cold-{label}-*.csv'))
 names=['nt','csc','geom','len','addr','all','allhot','bim8','bim16','bim8cold','tag','tagcold','lastpc','bim12cold','skew','filter','ref']
 print('set group cases count misses',' '.join(names))
 for s in sorted({k[0] for k in r}):
  for i in [0,9,12,13]:
   rows=[v for k,v in r.items() if k[0]==s and k[2]==i]
   if rows: print(s,i,len(rows),sum(v['nt']['total'] for v in rows),' '.join(str(sum(v[m]['miss'] for v in rows)) for m in names if m in rows[0]))
 return r
if __name__=='__main__':
 for l in sys.argv[1:]:summary(l)
