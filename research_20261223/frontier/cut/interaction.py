"""Recompute additive cycle and multiplicative speedup interactions. No coupling presumption."""
import csv,sys,itertools
from pathlib import Path
def overlap(a,b,j):
 return 1-1/a-1/b+1/(a*b*j)
# Rounded reported ratios from Constant & Sendag, Table III, https://arxiv.org/pdf/2608.11380
external=[('tc',1.85,1.76,1.77),('match',1.24,3.22,1.38),('sort',1.59,1.69,1.30),('probe-bst',1.27,1.30,1.66),('bfs',1.12,4.04,1.49),('cc',1.80,1.64,1.23),('rand',1.01,3.61,3.29)]
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['source','name','bp_speedup','mem_speedup','jss','overlap_pct','min_rounded_pct','max_rounded_pct'])
for name,a,b,j in external:
 # At a,b,j>1, overlap increases in a,b and decreases in j.
 e=.005
 w.writerow(['CS26_TableIII',name,a,b,j,*[round(x*100,3) for x in [overlap(a,b,j),overlap(a-e,b-e,j+e),overlap(a+e,b+e,j-e)]]])
for r,f in zip(csv.DictReader(open('normal.csv')),csv.DictReader(open('flat.csv')),strict=True):
 assert (r['name'],r['miss'])==(f['name'],f['miss'])
 t=int(r['cycles']);tb=t-int(r['saved']);tm=int(f['cycles']);tbm=tm-int(f['saved'])
 a=t/tb;b=t/tm;j=tm*tb/(t*tbm)
 paid=(t+tbm-tb-tm)/t
 assert abs(paid-overlap(a,b,j))<1e-9
 w.writerow(['cut',r['name'],round(a,5),round(b,5),round(j,5),round(paid*100,3),'',''])
