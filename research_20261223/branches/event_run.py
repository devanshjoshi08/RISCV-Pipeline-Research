from tiles_run import *
from event_stage import patch
cols='name,seed,mode,roi,total,refmiss,shadow,passive,miss,wins,losses,drift,changed,stale,spurious,missed,reverted,looplive,published,draws,allocdraws,target,digest,checksum'
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--match',default='.')
 p.add_argument('--exe',type=Path)
 p.add_argument('--label',default='trial')
 p.add_argument('--start',type=int,default=-1)
 p.add_argument('--stop',type=int,default=5)
 p.add_argument('--mask',type=int,default=31)
 p.add_argument('--warmup',type=int)
 p.add_argument('--repeat',type=int,default=1)
 p.add_argument('--vary-native',action='store_true')
 a=p.parse_args()
 env=os.environ.copy();env.pop('BRANCH_VARY_NATIVE',None)
 if a.vary_native:
  env['BRANCH_VARY_NATIVE']='1'
  assert a.label!='trial'
 exe=a.exe or stage('event',edit=patch)
 for ds in a.datasets:
  cmpfile=ROOT/f'rhythm-{ds}-{a.delay}.csv'
  compare={r['name']:r for r in csv.DictReader(cmpfile.open()) if r['model']=='changing'} if cmpfile.exists() else {}
  with (ROOT/f'event-{a.label}-{ds}.csv').open('w') as fo:
   print(cols,file=fo)
   for case,path,width,count,signature,total,first in series(ds):
    if not re.search(a.match,case):continue
    cmd=[exe,path,*map(str,(width,count,first if a.warmup is None else a.warmup,a.delay,a.start,a.stop,a.mask)),case]
    rows=subprocess.check_output(cmd,text=True,env=env).strip().splitlines()
    for _ in range(a.repeat-1):assert rows==subprocess.check_output(cmd,text=True,env=env).strip().splitlines()
    assert len(rows)==(a.stop-a.start)*a.mask.bit_count()
    for row in rows:
      r=dict(zip(cols.split(','),row.split(','),strict=True))
      if r['mode']=='base' and r['seed']=='-1' and case in compare and a.warmup is None:
        z=compare[case]
        assert r['total']==z['total'] and r['miss']==z['base'] and int(r['miss'])-int(r['passive'])==int(z['wins'])-int(z['losses']),(case,z,r)
      print(row,file=fo)
    print(ds,case,len(rows),flush=True)
    fo.flush()
if __name__=='__main__':main()
