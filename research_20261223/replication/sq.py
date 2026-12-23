from pathlib import Path
import hashlib,os,subprocess,sys
root=Path(__file__).resolve().parents[1]
exe=root/'scratch/bin/sq_recheck'
exe.parent.mkdir(exist_ok=True,parents=True)
subprocess.run(['make','-C',root/'memory','.build/v2events'],check=True,stdout=sys.stderr)
src=root/'memory/.build/v2events'
subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra',root/'replication/sq.cc','-o',exe],check=True)
a=root/'scratch/traces/'
items=sorted((a/'cbp').glob('*_0_0.gz'))+sorted((a/'spec26').glob('*.zstprefix'))
print('trace,warm,last_memory,tail,loads,fragments,multi,ready_overlap,later_overlap,verified_fragments,'+','.join(f'{s}{k}' for k in range(1,4) for s in ['clear','forward','fallback','partial','overflow','hidden'])+',sha256_events',flush=True)
for p in items:
    t=p.name.split('.')[0];cbp=p.suffix=='.gz'
    data=subprocess.check_output([src,'2400000' if cbp else '2000000','1',p])
    digest=hashlib.sha256(data).hexdigest()
    if t=='infra_0_0':assert digest=='7820ae8c9e4399af9ca1e7ad516bf30fd1bd1e2ef7a426448ac1802e053bd4a1'
    if t=='721':assert digest=='f5f74a4e63d6185456788a72318a951e0f1a81ab602470f3515bb745a1e9134d'
    for tail in [0,24]:
        row=subprocess.check_output([exe,t,'400000',str(tail)],input=data).decode().strip()
        print(row+','+digest,flush=True)
