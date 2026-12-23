import os,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here))
from run import traces
src=here/'symbols/heap.cpp';exe=here/'.build/heap'
subprocess.run([os.environ.get('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra','-Wpedantic',src,'-lz','-o',exe],check=True)
f=next(e.split('=',1)[-1]for e in traces(['fresh'])if e.startswith('fresh_int='))
subprocess.run([exe,f],check=True)
