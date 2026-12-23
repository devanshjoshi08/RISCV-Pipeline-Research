import csv,sys,subprocess,os
from pathlib import Path
here=Path(__file__).resolve().parents[1]
objects=[]
for source in ['cbp','cbp_extra']:
 for r in csv.DictReader((here.parent/'inputs'/(source+'_windows.csv')).open()):
  path=here.parent/'scratch/traces'/source/r['path']
  if len(sys.argv)==1 or path.stem in sys.argv[1:]:objects.extend([path.stem,path,r['instructions']])
exe=here/'.build/hidden_cas'
subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra','-Wpedantic',here/'symbols/hidden_cas.cpp','-lz','-o',exe],check=True)
subprocess.run([exe,*objects],check=True)
