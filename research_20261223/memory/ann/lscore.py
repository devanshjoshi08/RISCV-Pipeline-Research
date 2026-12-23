from collections import defaultdict,Counter
import csv,sys
for path in sys.argv[1:]:
 t=defaultdict(Counter)
 for row in csv.DictReader(open(path)):
  r={k:int(x)for k,x in row.items()};k=tuple(r[c]for c in ('n','m','build','ef','scheme'))
  assert r['w1']==r['lazy'] and r['ceiling']==r['pops']-1
  t[k].update(r);t[k]['queries']+=1
 print(path,'n m efc ef scheme q idmatch scorematch, row probes/query, refined eager/group/lazy/w8/w32 %, group→w8 and all→w8 byte sav%, batches8, peak queue')
 for k,c in t.items():
    p=c['queries'];den=c['rows']
    b=[4,4,5,6,4,4][k[-1]]
    if k[-1]==5:continue
    def bytes(x):return b*den+(8-b)*c[x]
    print(*k,p,c['library'],c.get('scores','?'),round(den/p,1),*(round(100*c[x]/den,1)for x in ('eager','group','lazy','w8','w32')),round(100*(1-bytes('w8')/bytes('group')),2),round(100*(1-bytes('w8')/(8*den)),2),round(c['b8']/p,1),round(c['q8']/p,1))
