from simref import *
from stage import stage
import argparse
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--limit',type=int,default=0)
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--length',type=int,default=64)
 p.add_argument('--permit',type=int,default=0)
 p.add_argument('--shift',type=int,default=0)
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 exe=a.exe or stage('replay')
 for ds in a.datasets:
  name='replay-%s-%d-%d-%d-%d'%(ds,a.delay,a.length,a.permit,a.shift)
  with (ROOT/(name+'.csv')).open('w') as fo, (ROOT/(name+'-runs.csv')).open('w') as log:
   print('name,mode,guard,all_n,test_n,miss,offered,ok,wins,losses,old,source_miss',file=fo)
   print('name,mode,src,dst,invert,source_start,start,calls,ok,wins,losses',file=log)
   for j,(case,path,width,count,signature,total) in enumerate(cases(ds)):
    if a.limit and j>=a.limit:break
    cmd=[exe,path,str(width),str(count),str(a.delay),str(a.length),str(a.shift),str(a.permit),case]
    rows=subprocess.check_output(cmd,text=True).strip().splitlines()
    summaries=0
    for r in rows:
     if r.startswith('A,'):
      z=r.split(',')
      assert len(z)==13 and int(z[4])==total,(case,z,total)
      print(r[2:],file=fo);summaries+=1
     else:
      assert r.startswith('S,') and len(r.split(','))==12,r
      print(r[2:],file=log)
    assert summaries==16
    print(case,'runs',len(rows)-16,flush=True)
    fo.flush();log.flush()
if __name__=='__main__':main()
