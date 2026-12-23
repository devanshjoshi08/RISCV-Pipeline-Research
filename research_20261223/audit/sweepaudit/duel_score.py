import csv,statistics as st
raw=list(csv.DictReader(open("duel.csv")))
assert len(raw)==192 and all(float(d['max_abs'])==0 and d['changed']=='0' for d in raw)
print("bitwise checks",sum(int(d['values']) for d in raw))
print('batch width selected test_ms_BLAS test_ms_Narrow')
with open('selected.csv','w') as f:
 out=csv.DictWriter(f,fieldnames=list(raw[0]));out.writeheader()
 for b in ['1','4']:
  for w in ['1','2','4','6']:
   rows=[d for d in raw if d['batch']==b and d['width']==w]
   train=[st.median(float(d['ns']) for d in rows if d['rep']=='0' and int(d['narrow'])==i) for i in (0,1)]
   winner=min(range(2),key=train.__getitem__)
   test=[st.median(float(d['ns']) for d in rows if d['rep']!='0' and int(d['narrow'])==i) for i in (0,1)]
   print(b,w,winner,*[round(v/1e6,2) for v in test])
   for d in rows:
    if d['rep']!='0' and int(d['narrow'])==winner:out.writerow(d)
