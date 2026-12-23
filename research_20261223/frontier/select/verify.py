import csv,statistics,sys
for f in sys.argv[1:]or ['verify.csv','qverify.csv']:
 d=list(csv.DictReader(open(f)))
 print(f,'kind B chunk T mode # active needed suspect rerun prep/us prep% matx totalx medianx win/base')
 for kind in ('binary','beam'):
  for B in ('1','4'):
   for c in ('1024','8192'):
    for temp in ('0','1'):
     a=[r for r in d if r['kind']==kind and r['batch']==B and r['chunk']==c and r['T']==temp]
     base=[r for r in a if r['mode']=='0']
     for mode in ('1','2'):
      alt=[r for r in a if r['mode']==mode]
      if not alt or len(alt)!=len(base):continue
      def mean(g,k):return statistics.mean(float(r[k])for r in g)
      def ratio(k):return mean(base,k)/mean(alt,k)
      p=[float(r['total'])/float(s['total'])for r,s in zip(base,alt)]
      print(kind,B,c,temp,mode,len(base),*[round(mean(alt,k)/int(B),3)for k in ['active','needed','suspect','replayed']],round(mean(alt,'prep'),1),round(100*mean(alt,'prep')/mean(alt,'total'),1),round(ratio('gemm'),3),round(ratio('total'),3),round(statistics.median(p),3),sum(y>1 for y in p))
