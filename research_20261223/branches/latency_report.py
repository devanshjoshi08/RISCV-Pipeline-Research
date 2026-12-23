from collections import Counter,defaultdict
import csv
def totals():
 groups=defaultdict(list)
 for row in csv.DictReader(open('latency.csv')):
    case=row.pop('case')
    key=tuple(int(row.pop(k)) for k in 'K width ports capacity delay phase look'.split())
    z={k:int(v) for k,v in row.items()}
    groups[key].append((case,z))
 yield from groups.items()
def render(groups):
 print('K width ports cap del phase look peak refpeak over128% read% stale% ref_stale% wait ref_wait wwait wref_wait wstale% wresident%')
 for key,rows in groups:
    z=sum((Counter(v) for _,v in rows),Counter())
    n=z['all_n'];m=z['bad_n']
    print(*key,max(v['peak'] for _,v in rows),max(v['peakref'] for _,v in rows),*[round(100*z[k]/n,2)for k in ('rate','read','stale','old')],*[round(z[k]/n,2)for k in ('wait','ref')],*[round(z[k]/m,2) for k in ('wdelay','wref')],round(100*z['wstale']/m,2),round(100-100*z['wmiss']/m,2))
if __name__=='__main__':render(totals())
