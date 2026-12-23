from collections import defaultdict
from csv import DictReader,writer
import sys
w=writer(sys.stdout,lineterminator='\n')
w.writerow('panel mode n needed kept active queries macRows both neither piraw priorGuard origConditional exactDisagreement'.split())
g=defaultdict(list)
for label in ['smol_early','smol_late','qwen_early','qwen_late']:
    idx={(x['sid'],x['draw'],x['scope'],x['guard']):x for x in DictReader(open('../envelope/'+label+'_2.csv'))}
    for x in DictReader(open('binary_'+label+'.csv')):
        k=x['sid'],x['draw'],'0' if x['mode'].startswith('pair') else '2'
        a,b=idx[k+('0',)],idx[k+('1',)]
        assert a['needed']==x['needed']
        x['piraw']=a['joint'];x['priorGuard']=b['joint'];x['origConditional']=b['cond']
        x['exactDisagreement']=int(x['mode'].endswith('exact') and x['kept']!=a['joint'])
        g[label,x['mode']].append(x);g['pooled',x['mode']].append(x)
for (label,mode),rows in g.items():
    cols='needed kept active queries macRows both neither piraw priorGuard origConditional exactDisagreement'.split()
    w.writerow([label,mode,len(rows),*[sum(int(x[c]) for x in rows) for c in cols]])
