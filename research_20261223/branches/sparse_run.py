from simref import *
from stage import stage
import argparse
def main():
 p=argparse.ArgumentParser()
 p.add_argument('dataset')
 p.add_argument('--limit',type=int,default=0)
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--lag',type=int,default=48)
 p.add_argument('--seed',type=int,default=13)
 p.add_argument('--shift',type=int,default=0)
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 exe=a.exe or stage('sparse')
 name='sparse-%s-%d-%d-%d-%d'%(a.dataset,a.delay,a.lag,a.seed,a.shift)
 with (ROOT/(name+'.csv')).open('w') as fo, (ROOT/(name+'-base.csv')).open('w') as log:
  print('name,pc,group,idx,test_n,test_miss,val_switches,val_saved,switches,saved',file=fo)
  print('name,digest,inst,test_n,test_miss,all_n,all_miss,resets,saturated',file=log)
  for j,(case,path,width,count,signature,total) in enumerate(cases(a.dataset)):
   if a.limit and j>=a.limit:break
   cmd=[exe,path,str(width),str(count),str(a.delay),str(a.lag),str(a.seed),str(a.shift),case]
   rows=subprocess.check_output(cmd,text=True).strip().splitlines()
   base=rows.pop().split(',')
   assert base[2]=='base' and int(base[6])==total,(case,base,total)
   print(case,signature,count,*base[4:],sep=',',file=log,flush=True)
   print(case,count,base[5],len(rows),flush=True)
   for r in sorted(rows):
    assert len(r.split(','))==10,r
    print(r,file=fo)
   fo.flush()
if __name__=='__main__':main()
