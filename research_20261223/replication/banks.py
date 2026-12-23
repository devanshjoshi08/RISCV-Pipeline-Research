from pathlib import Path
import csv,subprocess,os,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'memory'))
from runskew import allinputs
src=root/'memory/.build/v2events';bin=root/'scratch/bin/banks'
subprocess.run(['make','-C',root/'memory','.build/v2events'],check=True,stdout=sys.stderr)
subprocess.run([os.environ.get('CXX','c++'),'-O3','-std=c++20','-Wall','-Wextra',root/'replication/banks.cc','-o',bin],check=True)
ref={(r['stage'],r['trace'],r['model']):r for r in csv.DictReader((root/'memory/data/skew.9.csv').open())}
out=root/'replication/banks.csv'
with out.open('w')as f:
    print('stage,trace,policy,loads,eligible,bundled,boundary,set_loss,line_loss,unique_loss,broadcast,training_loss,layout',file=f,flush=True)
    for entry in allinputs(True):
        left,p=entry.split('=',1);stage,name=left.split(':')
        total={'v2':2000000,'phase2':1800000}.get(stage,2400000)
        z=subprocess.check_output([src,str(total),'9',p])
        maps=[ref[stage,name,m]['rotation']for m in ['warm_linear','warm_skew']]
        subprocess.run([bin,stage,name,*maps],input=z,stdout=f,check=True)
for r in csv.DictReader(out.open()):
    key=r['stage'],r['trace'],r['policy']
    if key not in ref:continue
    assert r['loads']==ref[key]['loads'] and r['set_loss']==ref[key]['lost'],(key,r['set_loss'],ref[key]['lost'])
