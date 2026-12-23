from pathlib import Path
import sys,csv
defs=Path('score.py').read_text().split('cl=records')[0].replace('n==262144','n==196608')
exec(defs)
a=records('Rotate*.csv'); b=records('Solo*.csv')
o=csv.writer(sys.stdout,lineterminator='\n')
o.writerow(['p','c','depth','reps','solo','packed','x17','pad','rot8','rot16','rot32','x17r','padr','r8r','r16r','r32r','soloBatch','packBatch','padBatch','rot16Batch','seeds16'])
for k,v in sorted(a.items()):
    s,p,c,d=k
    key=[(i,j)for i,j,a0 in v if a0==1]
    def m(w,i=0):return med(v[i0,j,w][i]for i0,j in key)
    def ratio(w,f=None):return med(v[i,j,1][0]/v[i,j,w][0]for i,j in key if f is None or i==f)
    def solo(i):return med(x[i]for x in b[k].values()) if k in b else 0
    ys=[1,17,16,-8,-16,-32]
    o.writerow([p,c,d,len(key),*[round(x,3)for x in [solo(0),*map(m,ys),*map(ratio,ys[1:]),solo(1),m(1,1),m(16,1),m(-16,1)]],'/'.join(str(round(ratio(-16,i),3))for i in sorted(set(i0 for i0,j in key)))])
