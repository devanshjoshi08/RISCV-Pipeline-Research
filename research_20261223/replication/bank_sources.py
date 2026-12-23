from pathlib import Path
import subprocess,csv,os,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'memory'))
from runskew import allinputs
src=root/'memory/.build/v2events'
exe=root/'scratch/bin/bank_sources'
subprocess.run(['make','-C',root/'memory','.build/v2events'],check=True,stdout=sys.stderr)
subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Wall','-Wextra',root/'replication/bank_sources.cc','-o',exe],check=True)
ref={(r['stage'],r['trace'],r['model']):r for r in csv.DictReader((root/'memory/data/skew.9.csv').open())}
out=root/'replication/bank_sources.csv'
with out.open('w')as f:
    print('stage,trace,layout,loads,eligible,full_cover,data_ready,merged,lat13,raw,'+','.join(f'{s}_{t}'for s in ['single','ready','merge','long']for t in ['blind','pred','full']),file=f,flush=True)
    for entry in allinputs(True):
        stname,p=entry.split('=',1);stage,name=stname.split(':')
        size={'v2':2000000,'phase2':1800000}.get(stage,2400000)
        z=subprocess.check_output([src,str(size),'9',p])
        maps=[ref[stage,name,m]['rotation']for m in ['warm_linear','warm_skew']]
        subprocess.run([exe,stage,name,*maps],input=z,stdout=f,check=True)
