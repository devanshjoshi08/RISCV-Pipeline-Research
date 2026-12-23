import csv,sys
rows=list(csv.DictReader(open(sys.argv[1])))
print('server mode Δns NOP LDR L1 L2 PST early, LDR late, Δh, coverage')
a={(r['writer'],r['reader'],r['op'],r['timing'],r['offset']):r for r in rows}
for i in [0,3,2,1]:
 for j in range(6):
  def get(k,t='early',f='dt',o='64'):
   return round(float(a[str(i),str(j),k,t,o][f]),2)
  print(i,j,*[get(k)for k in ['nop','load','pld1','pld2','pst1']],get('load','late'),get('load',f='dh'),get('load',f='cnear'))
