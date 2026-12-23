from tiles_run import *
import gzip
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--match',default='.')
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 exe=a.exe or stage('upstream')
 for ds in a.datasets:
  cols='name,pc,n,miss,covered,old,child,reachable,extra,relation,extra_reg,direct,grand,oracle_link,oracle_old,from_ea,from_value,from_left,from_right,extra_old,inflight_only'
  with gzip.open(ROOT/f'upstream-{ds}-{a.delay}.csv.gz','wt') as fo:
   print(cols,file=fo)
   for case,path,width,count,*_ in series(ds):
    if not re.search(a.match,case):continue
    assert 0<count<=4000000
    cmd=[exe,path,*map(str,(width,count,a.delay)),case]
    rows=subprocess.check_output(cmd,text=True).strip().splitlines()
    for row in sorted(rows):
      r=dict(zip(cols.split(','),row.split(','),strict=True))
      print(row,file=fo)
    print(ds,case,len(rows),flush=True)
if __name__=='__main__':main()
