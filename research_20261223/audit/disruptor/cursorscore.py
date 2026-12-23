from pathlib import Path
import sys,csv
defs=Path('score.py').read_text().split('cl=records')[0].replace('n==262144','n==196608')
exec(defs)
a=records('Cursor*.csv')
o=csv.writer(sys.stdout,lineterminator='\n')
o.writerow(['size','p','c','depth','reps','base','slot','hint','scan','scanHint','slotR','hintR','scanR','scanHintR','slotHintR','scanHintBothR','baseBatch','slotBatch','scanBatch','baseRetry','slotRetry','scanRetry','slotSeeds','scanSeeds'])
for k,v in sorted(a.items()):
    s,p,c,d=k; key=[(i,j)for i,j,a0 in v if a0==1]
    def m(w,i=0):return med(v[i0,j,w][i]for i0,j in key)
    def ratio(w,x=1,f=None):return med(v[i,j,x][0]/v[i,j,w][0]for i,j in key if f is None or i==f)
    def seeds(w):return '/'.join(str(round(ratio(w,1,i),3))for i in sorted(set(i0 for i0,j in key)))
    o.writerow([s,p,c,d,len(key),*[round(x,3)for x in [*map(m,range(1,6)),*map(ratio,range(2,6)),ratio(2,3),ratio(5,3),*[m(y,t)for t in (1,2)for y in (1,2,4)]]],seeds(2),seeds(4)])
