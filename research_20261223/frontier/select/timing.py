import csv,statistics,sys
for path in sys.argv[1:]or ['timing.csv','qtiming.csv']:
 data=list(csv.DictReader(open(path))); print(path,'batch,nodes,chunk,mat_ratio,total_ratio,prep,base_total,reduced_total')
 for b in [1,4]:
  for n in [31,63]:
   for c in [1024,8192]:
    g=[r for r in data if int(r['batch'])==b and int(r['nodes'])==n and int(r['chunk'])==c]
    if len(g)!=8:continue
    def med(k,full):
     return statistics.median(float(r[k])for r in g if (int(r['width'])==n)==full)
    print(b,n,c,*[round(med(k,True)/med(k,False),3)for k in ('mat','total')],round(med('prep',False),2),round(med('total',True),1),round(med('total',False),1))
