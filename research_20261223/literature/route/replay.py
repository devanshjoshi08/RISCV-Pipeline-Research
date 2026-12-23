from pathlib import Path
import hashlib,os,csv,subprocess,sys
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
DIR=HERE.parent/'.work/route'
DIR.mkdir(exist_ok=True,parents=True)
NG=BASE/'branches/temp/ng/wide'
v=bool(os.getenv('INCLUSION'))
if not (NG/'seznec_cbp2025.h').exists():
    raise SystemExit('Requires branches/ng_source.py wide header')
assert hashlib.sha256((NG/'seznec_cbp2025.h').read_bytes()).hexdigest()=='5235d0d142c196bed60494d33fe123f964c30c9256a323a3a9327f51f9b7e5aa'
subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-DINCLUSION' if v else '-UNUSED','-fwrapv','-Wall','-Wextra','-Wno-unused-parameter','-Wno-unused-variable','-Wno-unused-but-set-variable','-I'+str(NG),HERE/'probe.cc','-o',DIR/'probe','-lz'],check=True)
edges={r['name']:r for r in csv.DictReader((BASE/'frontend/server_census.csv').open())}
if v:print('name,roi,high,late,kind,entries,miss,any,ihit,represented,represented_hit,same',flush=True)
else:print('name,layout,roi,kind,high,resets,miss,cold,ihit,pred_pg,prior4,pg1,line1,pg4,line4,pg8,line8,page_only4,last_t,deficit,page_only_def,immediate,lte1,lte2,lte4',flush=True)
with (DIR/'stderr').open('w') as err:
    for r in csv.DictReader((BASE/'inputs/server_prefix.csv').open()):
        name=r['name']
        if len(sys.argv)>1 and name not in sys.argv[1:]:continue
        p=BASE/'scratch/traces/server'/r['path']
        e=BASE/'scratch/edges/server'/(name+'.edge')
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
        assert hashlib.sha256(e.read_bytes()).hexdigest()==edges[name]['edge_sha256']
        subprocess.run([DIR/'probe',p,e,name,'750000','3000000'],stderr=err,check=True)
