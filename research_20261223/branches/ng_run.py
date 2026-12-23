from tiles_run import series,ROOT
from ng_source import directory,build,variants
import argparse,csv,subprocess,re
cols='trace,delay,scale,seed,mode,total,ref,miss,changed,attempts,covered,banned,writes,depthsum,digest'
modes=['stock','exact','recent','same','compact','deep','every','raw','before','key3','pc3','same3','key2','stream','endok','pref4','pref1','ctx1','ctx128','key3l','flip3','prior3','key1','twice','succ','dual','row64','rowany','rowsame','rowind','rowlong','rowshort','rowmid','rowpc','sparse','sparsepc','last2','lastflip','lastpc','dense','paired','bracket','brfixed','fixed9']
def capture(exe,path,case,width,count,first,mask,delay,shift,begin,end):
 cmd=[exe,path,case,*map(str,[width,count,first,mask,delay,shift,begin,end])]
 res=subprocess.run(cmd,capture_output=True,text=True)
 if res.returncode:raise RuntimeError(str(cmd)+'\n'+res.stderr[-1024:])
 rows=res.stdout.strip().splitlines()
 assert len(rows)==mask.bit_count()*(end-begin),(case,rows[:3],res.stderr[:128])
 return [dict(zip(cols.split(','),r.split(','),strict=True)) for r in rows]
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--match',default='.')
 p.add_argument('--delay',type=int,default=0)
 p.add_argument('--scale',type=int,default=2,choices=[0,2])
 p.add_argument('--label',default='P')
 p.add_argument('--mask',type=int,default=511)
 p.add_argument('--start',type=int,default=-1)
 p.add_argument('--stop',type=int,default=0)
 p.add_argument('--variant',choices=variants,default='native')
 p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 assert a.mask&1
 if a.variant!='native':assert a.label not in ('P','K','L','X')
 stage=directory(a.variant)
 if not a.reuse:build(a.variant)
 for ds in a.datasets:
  with (ROOT/f'ng-{a.label}-{a.delay}-{ds}.csv').open('w') as fo:
   w=csv.DictWriter(fo,fieldnames=cols.split(','));w.writeheader()
   for case,path,width,count,sig,total,first in series(ds):
    if not re.search(a.match,case):continue
    shift=a.scale if width else 0
    rows=capture(stage/'trial',path,case,width,count,first,a.mask,a.delay,shift,a.start,a.stop)
    if a.start==-1:
      nominal=capture(stage/'stock',path,case,width,count,first,1,a.delay,shift,-1,0)[0]
      for k in ('trace','total','ref','miss','changed','digest'):assert rows[0][k]==nominal[k],(rows[0],nominal)
    for r in rows:w.writerow(r)
    fo.flush();print(ds,case,rows[0]['ref'],flush=True)
if __name__=='__main__':main()
