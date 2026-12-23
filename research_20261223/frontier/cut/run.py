from pathlib import Path
import csv,sys,os,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('../../branches').resolve()))
from simref import cases
if os.getenv('HEAD'):print('name,n,policy,budget,cycles,total,requests,discount,isolated,joint,critical,invisible,hiddencost,linkedhidden',flush=True)
elif os.getenv('FLIGHT'):print('name,n,policy,budget,cycles,total,requests,discount,isolated,joint,misses,branch,wrong',flush=True)
elif os.getenv('SERVICE'):print('name,n,regime,policy,budget,cycles,total,requests,discount,isolated,joint',flush=True)
elif os.getenv('COUPLE'):print('name,n,mode,denom,misses,paid,selected,scaled,overlap,base,bp,mem,both,interaction',flush=True)
elif os.getenv('OVERRIDE'):print('name,group,target,risk,branches,miss,gain,cycles,win,loss,profit,cost,joint',flush=True)
elif os.getenv('AGING'):print('name,group,permille,delay,branches,miss,gain,cycles,eligible,ceiling,selected,errors,value,joint',flush=True)
elif os.getenv('SCORES'):print('name,group,target,budget,branches,miss,late,costly,gain,cycles,selected,errors,slow,exposed,value,joint',flush=True)
else:print('name,n,cycles,branches,miss,res,cost,delayed,zero,late,latezero,exposed,avail,available,saved',flush=True)
for dataset in sys.argv[1:]:
 for name,path,width,n,_,total in cases(dataset):
  if os.getenv('ONE') and name!=os.getenv('ONE'):continue
  subprocess.run(['./probe',path,name,str(width),os.getenv('N',str(n))],check=True)
