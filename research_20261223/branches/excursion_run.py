from tiles_run import series,ROOT
from stage import stage
import argparse,re,subprocess
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--match',default='.')
 p.add_argument('--label',default='P')
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--shift',type=int,default=2)
 p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 exe=ROOT/'temp/excursion' if a.reuse else stage('excursion')
 for ds in a.datasets:
    with open(f'excursion-{a.label}-{ds}.csv','w') as f:
       print('case,mode,branches,miss,sites,eligible,net,wins,flips,top,topmiss,pc',file=f)
       for case,path,width,count,*_ in series(ds):
          if not re.search(a.match,case):continue
          cmd=[exe,path,width,count,a.delay,a.shift if width else 0,case]
          s=subprocess.check_output(list(map(str,cmd)),text=True)
          assert len(s.strip().splitlines())==45
          f.write(s);f.flush()
          print(ds,case,*[(z.split(',')[1],int(z.split(',')[6])) for z in s.strip().splitlines()[-2:]],flush=True)
if __name__=='__main__':main()
