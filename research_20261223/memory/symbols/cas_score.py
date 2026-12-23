import csv,sys
rs=list(csv.DictReader(open(sys.argv[1])))
print('windows',[(w,sum(int(r['n'])for r in rs if r['trace']==w and r['half']=='0'))for w in sorted(set(r['trace']for r in rs))])
for group in ('infra_1_0','held'):
 for half in ['0','1']:
  xs=[r for r in rs if (r['trace']=='infra_1_0')==(group=='infra_1_0')and r['half']==half]
  print(group,half,'pcs',len(set(r['pc']for r in xs)),{k:sum(int(r[k])for r in xs)for k in rs[0]if k not in ['trace','pc','half']})
  print('bad',[(r['trace'],r['pc'],r['strongnew'],r['strongold'],r['strongother']) for r in xs if int(r['strongold'])or int(r['strongother'])][:6])
