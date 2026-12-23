import csv,sys
from collections import Counter,defaultdict
rows=list(csv.DictReader(open(sys.argv[1])))
for k in ['tsmiss','trmiss','imiss','dmiss']:
 s=sorted([x for x in rows if int(x[k])],key=lambda x:-int(x[k]))
 print(k,len(s),sum(int(x[k])for x in s),[(x['trace'],x['pc'],x[k]) for x in s[:7]])
 print('other',[(x['trace'],x['pc'],x[k])for x in s if not x['trace'].startswith('int_1')][:5])
