import csv,statistics as st,math,sys
def ratio(v):
 m=st.mean(v);err=2.365*st.stdev(v)/len(v)**.5
 return math.exp(m),math.exp(m-err),math.exp(m+err),sum(x>0 for x in v)
out=csv.writer(sys.stdout)
out.writerow('heads,k,arm,n,waves,waves_se,ms,ms_per_wave,speed,lo,hi,wins,wave_speed,wave_lo,wave_hi,wave_wins'.split(','))
for h in [8,9]:
 for k in [0,50]:
  with open(f'flat_{h}_{k}.csv')as f:rows=[r for r in csv.DictReader(f)if r['n']=='32']
  name=('ranked'if h==8 else'nine')+('50'if k else '')+'.csv'
  with open(name) as f:old={(r['lane'],r['arm']):r for r in csv.DictReader(f)}
  for r in rows:
   if r['arm']=='flat':continue
   o=old[r['lane'],r['arm']]
   assert all(r[z]==o[z]for z in ['waves','corrections','changes','suffix','slots','max_ticks'])
  def field(arm,k):
   grp=sorted([r for r in rows if r['arm']==arm],key=lambda r:int(r['lane']))
   assert len(grp)==8
   return [float(r[k])for r in grp]
  def span(arm):return [x/n for x,n in zip(field(arm,'ms'),field(arm,'waves'))]
  for arm in sorted({r['arm']for r in rows}):
   w=field(arm,'waves')
   r=[math.log(x/y)for x,y in zip(field(arm,'ms'),field('flat','ms'))]
   a=[math.log(x/y)for x,y in zip(span(arm),span('flat'))]
   out.writerow([h,k,arm,len(w),st.mean(w),st.stdev(w)/math.sqrt(len(w)),st.mean(field(arm,'ms'))/32,st.mean(span(arm)),*ratio(r),*ratio(a)])
