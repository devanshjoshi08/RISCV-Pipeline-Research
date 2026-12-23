"""Compare frozen PIP run-based interventions with independent fixed-width PIP web logs."""
import csv,gzip,sys,bisect
from collections import defaultdict,Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def run(path):
 data=defaultdict(list)
 for row in csv.DictReader(gzip.open(path,'rt')):
   case,j=row['name'].split('.')
   if case.startswith('web_') and row['model']=='changing' and j=='2':data[case].append(row)
 for case,rows in data.items():
   events=defaultdict(list);index={};positions=defaultdict(list)
   for line in gzip.open(ROOT.parent/f'audit/anchor_web/pip.{case}.policy2.lag2.gz','rt'):
      r=list(map(int,line.split()))
      assert len(r)==45
      pc=hex(r[0])[2:]
      index[pc,r[1]-1]=len(events[pc]);events[pc].append(r)
      positions[pc].append(r[1]-1)
   for row in rows:
      a,b=row['source'],row['pc']
      if a not in events or b not in events:continue
      n,t0,stop=map(int,[row['n'],row['start'],row['ended']])
      i,j=index[a,stop],index[b,t0];q=index[b,n]
      x,y=int(row['source_count']),int(row['rank'])
      assert q==j+y and i>=x and stop<t0<n
      src=events[a][i-x:i];dst=events[b][j:q]
      assert len(src)==x and len(dst)==y
      assert all(u[10]==int(row['src_direction']) for u in src)
      assert all(u[10]==dst[0][10] for u in dst)
      assert events[a][i][10]!=src[-1][10]
      vote=1-int(row['base'])
      z=events[b][q]
      assert int(row['taken'])==z[10]
      p=[u[37] for u in src];r=[u[37] for u in dst]
      predsame=vote==z[7]
      gain=int(vote==z[10])-int(z[7]==z[10])
      yield dict(case=case,src=a,dst=b,n=n,count=x,target=y,delta=stop-t0,
         equal=sum(u==v for u,v in zip(p,r)),overlap=len(set(p)&set(r)),same_seq=int(p==r),same_set=int(set(p)==set(r)),nonzero=sum(x!=0 for x in p),src_distinct=len(set(p)),dst_distinct=len(set(r)),
         src_end=events[a][i][4],dst_fetch=events[b][j][3],issue=z[3],exec=z[4],base=z[7],taken=z[10],vote=vote,gain=gain,
         discovery_gain=int(row['win'])*2-1,unseen=int(row['unseen']))
def main():
 out=list(run(ROOT/'timed-pip-ab-400000-2.csv.gz'))
 with (ROOT/'web_pair.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
 sums=defaultdict(Counter)
 for r in out:
   keys=['count','target','equal','overlap','same_seq','same_set','nonzero','src_distinct','dst_distinct','gain','discovery_gain','unseen']
   c=Counter({k:r[k] for k in keys})
   c.update(dict(n=1,early=r['src_end']+2<=r['dst_fetch'],useful=r['src_end']+2<=r['issue']))
   sums[r['src'],r['dst']].update(c)
 for k,v in sums.items():print(k,dict(v))
if __name__=='__main__':main()
