import csv,statistics as st
s={}
for d in csv.DictReader(open('bench.csv')):
 if d['lane']=='29':continue
 s.setdefault(d['name'],{})[d['lane']]=(float(d['elapsed_ms']),int(d['waves']),d['hash'])
assert len(s)==9 and all(len(z)==8 for z in s.values())
t=s['tree']
print('arm mean_ms median_ms mean_waves paired_median_vs_tree geomean wins')
for k,v in sorted(s.items()):
 x=[d[0] for d in v.values()]
 q=[d[0]/t[i][0] for i,d in v.items()]
 print(k,round(st.mean(x),3),round(st.median(x),3),st.mean(d[1] for d in v.values()),round(st.median(q),4),round(st.geometric_mean(q),4),sum(u>1 for u in q))
for k in ['ar1','ar2']:
 z=[min(s[name][i][0] for name in s if name.startswith(k))/v[0] for i,v in t.items()]
 print(k,'oracle ratios',*[round(i,3) for i in z],round(st.median(z),4))
print('equal singleton vs two',sum(s['ar1'][i][2]==s['ar2'][i][2] for i in t))
