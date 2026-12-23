from pathlib import Path
import sys,os,subprocess
root=Path(__file__).resolve().parents[1]
exe=root/'scratch/bin/ap_census'
exe.parent.mkdir(exist_ok=True,parents=True)
src=root/'memory/.build/v2events'
subprocess.run(['make','-C',root/'memory','.build/v2events'],check=True,stdout=sys.stderr)
subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra',root/'interval/census.cc','-o',exe],check=True)
base=root/'scratch/traces'
paths=sorted((base/'cbp').glob('*_0_0.gz'))+sorted((base/'spec26').glob('*.zstprefix'))+sorted((base/'spec26_phase2').glob('*.zstprefix'))
subprocess.run([exe,'header','0','0'],stdin=subprocess.DEVNULL,check=True)
for p in paths:
    count=2400000 if p.suffix=='.gz' else 2000000 if p.parent.name=='spec26' else 1800000
    data=subprocess.check_output([src,str(count),'9',p])
    for tail in [0,24]:
        subprocess.run([exe,p.stem,'400000',str(tail)],input=data,check=True)
