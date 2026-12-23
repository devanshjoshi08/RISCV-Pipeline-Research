from pathlib import Path
import csv,statistics as s, collections
import os
root=Path(__file__).parent
if os.getenv("PATCHED"):root=root/"patched"
db={}
for t,f in enumerate(('panel','paired')):
    tab=db[t]=collections.defaultdict(dict)
    for z in csv.DictReader(open(root/(f+'.csv'))):
        n,lane=map(int,(z['n'],z['lane']))
        if lane==4:continue
        k=z['method']+z.get('dispatch','')
        tab[n,lane][k]=(float(z['ms']),int(z['passes']),z['sha'])
for key in db[0]:
    a,b=db[0][key],db[1][key]
    for k in ['joined','furthest','serial2']: assert b[k][1:]==a[k+'8'][1:]
    assert b['ar1'][1:]==a['ar14'][1:]
    assert a['ar24'][1:]==a['ar232'][1:]==b['ar2u1'][1:]==b['ar2u4'][1:]
    assert a['joined8'][1:]==a['serial28'][1:]
for n in (64,128):
    for t,tab in db.items():
        group=[v for k,v in tab.items()if k[0]==n];r=['joined8','joined'][t]
        for k in sorted(group[0]):
            rate=[v[k][0]/v[r][0]for v in group]
            print(n,t,k,'%.4f'%s.geometric_mean(rate),sum(i>1 for i in rate),len(rate),'%.2f'%s.mean(v[k][1]for v in group))
    for meth in ('joined','furthest'):
        bars=collections.defaultdict(list)
        for key,a in db[0].items():
            if key[0]!=n:continue
            b=db[1][key]
            den=(a[meth+'8'][0]+b[meth][0])/2
            bars['best_direct'].append(min(a['ar14'][0],a['ar24'][0],a['ar232'][0],b['ar1'][0],b['ar2u1'][0],b['ar2u4'][0])/den)
            bars['best_ar2'].append(min(a['ar24'][0],a['ar232'][0],b['ar2u1'][0],b['ar2u4'][0])/den)
            bars['matched_serial'].append((a['serial28'][0]+b['serial2'][0])/(2*den))
            bars['furthest'].append((a['furthest8'][0]+b['furthest'][0])/(2*den))
        for k,v in bars.items():
            print(n,meth,k,round(s.geometric_mean(v),4),sum(i>1 for i in v),[round(i,3)for i in v])
