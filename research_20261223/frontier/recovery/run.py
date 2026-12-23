from pathlib import Path
import csv,sys,os,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('../../branches').resolve()))
from simref import cases
print('name,rob,w,n,cycles,cond,miss,wait4,wait8,wait16,dep,missdep,older,sum,peak,p95,p99,over16,over32,over48,same,other,post4,max4,post8,max8,post16,max16,post32,max32,slots,width,hidden,fwd,bi,expf,expb,lostf,lostb',flush=True)
for dataset in sys.argv[1:]:
 for name,path,width,n,_,total in cases(dataset):
  subprocess.run(['./pressure',path,name,str(width),str(n),os.getenv('ROB','384'),os.getenv('W','6')],check=True)
