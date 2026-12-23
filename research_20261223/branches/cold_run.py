from tiles_run import series,ROOT
from stage import stage
import argparse,re,subprocess
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--match',default='.')
 p.add_argument('--label',default='P')
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--scale',type=int,default=160)
 p.add_argument('--bits',type=int,default=16,choices=range(9,17))
 p.add_argument('--perceptron',type=int,default=0)
 p.add_argument('--icache',type=int,default=0,choices=[0,32,64,128,256,512])
 p.add_argument('--reference',action='store_true')
 p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 src=(ROOT/'branch_io.h').read_text();assert src.count('   count++;')==1
 (ROOT/'temp').mkdir(exist_ok=True)
 (ROOT/'temp/prepared.h').write_text(src.replace('   count++;','   cold::feed(a,count);count++;').replace('#include "macro.h"', ''))
 exe=ROOT/'temp/cold' if a.reuse else stage('cold')
 for ds in a.datasets:
    with open(f'cold-{a.label}-{ds}.csv','w') as f:
       print('case,mode,group,total,taken,miss,gain,cost',file=f)
       for case,path,width,count,*_ in series(ds):
          if not re.search(a.match,case):continue
          cmd=[exe,path,width,count,a.delay,a.scale,case,a.bits,a.perceptron,a.icache,int(a.reference)]
          s=subprocess.check_output(list(map(str,cmd)),text=True)
          assert len(s.strip().splitlines())==14*(19+int(a.reference))
          f.write(s);f.flush()
          print(ds,case,flush=True)
if __name__=='__main__':main()
