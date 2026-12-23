from pathlib import Path
import csv,sys,os,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('../../branches').resolve()))
from simref import cases
header=open('normal.csv').readline().strip().split(',')
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['name','rob','w','cap','penalty','n','cycles','peak','cond','miss'])
for dataset in sys.argv[1:]:
 for name,path,width,n,_,total in cases(dataset):
  for cap,extra in [(16,0),(24,0),(32,0),(48,0),(0,0),(0,1)]:
   env={**os.environ,'LIMIT':str(cap),'PENALTY':str(extra)}
   text=subprocess.check_output(['./pressure',path,name,str(width),str(n),os.getenv('ROB','384'),os.getenv('W','6')],text=True,env=env)
   row=dict(zip(header,text.splitlines()[0].split(',')))
   out.writerow([name,row['rob'],row['w'],cap,extra,*[row[k] for k in ('n','cycles','peak','cond','miss')]])
   sys.stdout.flush()
