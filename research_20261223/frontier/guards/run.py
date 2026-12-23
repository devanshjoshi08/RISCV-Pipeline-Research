from pathlib import Path
import csv,sys,os,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('../../branches').resolve()))
from simref import cases
exe=os.getenv('EXE','./tiers')
subprocess.run([exe],check=True)
for d in sys.argv[1:] or ['cbp0_0']:
 for name,path,w,n,_,x in cases(d):
  if os.getenv('ONE') and os.getenv('ONE')!=name:continue
  subprocess.run([exe,path,name,str(w),os.getenv('N',str(n))],check=True)
