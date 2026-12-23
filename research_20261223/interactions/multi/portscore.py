from pathlib import Path
import csv,sys
from collections import defaultdict
here=Path(__file__).resolve().parent
def read(name):
    return list(csv.DictReader((here/name).open()))
def main():
    phases=read('permute.csv')+read('permute_next.csv')
    for step in '01':
        members=[m for m in phases if m['latency']=='1' and m['name'].endswith(step)]
        assert len(members)==28
        print(step,len(members),'nonmove',sum(int(x['unary'])+int(x['binarySmall'])+int(x['binary64'])>0 for x in members),'unresolved store writes',sum(int(x['unresolved_store_update']) for x in members),file=sys.stderr)
        assert all(r['unresolved_store_update']==r['status_like_store'] for r in members)
    sites=defaultdict(dict)
    for r in read('sites.csv'):
        if int(r['k'])<3:continue
        key=r['pc'],r['k'],r['lanes'],r['m']
        assert key not in sites[r['name']]
        sites[r['name']][key]=int(r['test'])
    for a in sorted(sites):
        for b in sorted(sites):
            if a==b:continue
            n=sum(sites[a].values());match=sum(v for k,v in sites[a].items() if k in sites[b])
            if n and match>0:print(a,b,'same PC and permutation',match,n,round(match/n,4),file=sys.stderr)
    data=defaultdict(dict)
    for r in read('ports.csv'):
        if r['latency']!='1':continue
        key=tuple(int(r[k]) for k in ['vports','sports','fused'])
        data[r['name']][key]=r
    writer=csv.writer(sys.stdout,lineterminator='\n')
    choices=[(0,0,0),(2,1,0),(2,1,1),(2,2,0),(4,2,0),(4,2,1)]
    writer.writerow(['name','moves','dup','unary','binary','complements','eligible','invalid',*[f'V{v}S{s}F{f}' for v,s,f in choices]])
    for name,x in sorted(data.items()):
        def measure(t):
            r=x[t];return round(100*(int(r['t_dup'])/int(r['t_all'])-1),4)
        r=x[choices[0]];binary=int(r['binary64'])+int(r['binarySmall'])
        assert sum(sites[name].values())==binary+int(r['unary'])
        writer.writerow([name,r['move'],r['dup'],r['unary'],binary,r['complements'],r['eligible'],r['failed'],*map(measure,choices)])
if __name__=='__main__':main()
