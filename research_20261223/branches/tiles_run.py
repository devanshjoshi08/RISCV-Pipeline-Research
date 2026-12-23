from simref import *
from stage import stage
import argparse,re
def series(ds):
 if ds=='gtrace_last':
  for r in csv.DictReader((ROOT/'hidden_late.csv').open()):
   path=EX/'scratch/traces/gtrace_last'/r['path']
   assert sha(path)==r['sha256']
   yield r['name'],path,64,int(r['macros']),r['sha256'],None,-1
 elif ds in ('server_long','spec26_compilers','spec26_phase2','Graph','spec26_phase2_long'):
  path=EX/'inputs'/((ds+'_prefix' if ds=='Graph' else ds)+'.csv')
  folder=EX/'scratch/traces'/('spec26_long' if ds=='spec26_compilers' else ds)
  for r in csv.DictReader(path.open()):
   name,file=r['name'],folder/r['path']
   assert sha(file)==r['sha256']
   skip={'server_long':4000000,'spec26_compilers':1800000,'spec26_phase2_long':1800000}.get(ds,-1)
   yield name,file,512 if ds.startswith('spec') else 64,0,r['sha256'],None,skip
 else:
  for r in cases(ds):yield *r,-1
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--match',default='.')
 p.add_argument('--name',default='C1')
 p.add_argument('--shape',choices=['base','small','large'],default='base')
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--capacity',type=int,default=512)
 p.add_argument('--guard',type=int,default=32)
 p.add_argument('--minmiss',type=int,default=2)
 p.add_argument('--closed',type=int,nargs='+',default=[0,1])
 p.add_argument('--shift',type=int,default=0)
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 if a.name=='C1' and (a.shape,a.delay,a.capacity,a.guard,a.minmiss,a.shift)!=('base',64,512,32,2,0):p.error('Specify non-default --name for other configs')
 exe=a.exe or stage('tiles',shape=a.shape)
 for ds in a.datasets:
  name='tiles-%s-%s'%(a.name,ds)
  with (ROOT/(name+'.csv')).open('w') as fo:
   print('name,mode,closed,count,start,total,repeat_ip,all_cond_self,cond_self,taken_self,branches,misses,offered,correct,wins,losses,updates,accesses,writes,matches,evicts,failed,active,unavailable',file=fo)
   for case,path,width,count,signature,total,first in series(ds):
    if not re.search(a.match,case):continue
    base=None
    for closed in a.closed:
     cmd=[exe,path,*map(str,[width,count,first,a.delay,a.capacity,a.guard,a.minmiss,closed,a.shift]),case]
     rows=subprocess.check_output(cmd,text=True).strip().splitlines()
     assert len(rows)==(1 if closed else 4)
     for r in rows:
      z=r.split(',')
      assert len(z)==24 and (not total or int(z[5])==total),(case,z,total)
      print(r,file=fo)
      if z[1]=='cross':
       miss,win,loss=map(int,[z[11],z[14],z[15]])
       if not closed:base=miss
       print(ds,case,z[3],closed,win-loss,'of',miss,'net',base-miss+win-loss if base else '?',flush=True)
     fo.flush()
if __name__=='__main__':main()
