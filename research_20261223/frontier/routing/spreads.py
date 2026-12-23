import csv
for stem in ('sage','olmo'):
 all=list(csv.DictReader(open(stem+'_spread.csv')))
 print(stem,'avg 25%-extra storage. R B, floor, EP, TP2, TP4, whole, slice, half, spread, open, split gain %, fanouts EP/TP2/TP4, movable%, movable all%')
 for R in ('4','8','16'):
  for B in ('1','4','16','32'):
   q={r['method']:r for r in all if r['R']==R and r['B']==B and r['eighths']in ('2','0')}
   def v(k,f='units'):return int(q[k][f])/int(q[k]['cases'])
   def pct(k):return round(100*v(k,'flexible')/v(k,'candidates'),1)
   print(R,B,round(v('ep','ideal')/16,2),*[round(v(k)/16,2)for k in ('ep','tp2','tp4','whole','slice','half','spread','open')],round(100-100*v('slice')/v('whole'),2),*[round(v(k,'sends')/int(B),2)for k in ('ep','tp2','tp4')],pct('whole'),pct('spread'))
