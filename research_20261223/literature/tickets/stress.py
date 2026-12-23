"""Differential test of the exact generated predictor, without writing to branches/."""
from pathlib import Path
import ast,hashlib,subprocess,os,csv,sys
base=Path(__file__).resolve().parent
br=base.parent.parent/'branches'
d=base.parent/'.work/tickets'
d.mkdir(parents=True,exist_ok=True)
def source(key,digest):
    b=(br/key).read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest,key
    return b.decode()
def select(s,fns):
    q=ast.parse(s)
    q.body=[n for n in q.body if type(n) is ast.FunctionDef and n.name in fns]
    ns={'variants':['wide']};exec(compile(q,'<extracted>','exec'),ns);return ns
cfg=select((br/'ng_source.py').read_text(),['adjust'])
ref=cfg['adjust'](source('temp/ng/seznec_cbp2025.h','f1d932a82054a430be46a79c172c721b1368e8b2f0c2e28aca0c8cf0eab548fb'),'wide')
assert hashlib.sha256(ref.encode()).hexdigest()=='5235d0d142c196bed60494d33fe123f964c30c9256a323a3a9327f51f9b7e5aa'
gen=select(source('metadata.py','7661590003c52e036b49bf31ffe8218bfdac71389d401e2fbe5a9adc88b4f8fa'),['one','rewrite'])
trial=gen['rewrite'](ref)
assert hashlib.sha256(trial.encode()).hexdigest()=='acd9dd5738b556bf16b5cc1f59e52345dbc64fa7be818e521249e049d6918afe'
aux=source('metadata.hh','34c0d5147432f5ecba1fd457c72163fc739adabfedadacb1d293062dc4c2db06')
(d/'LICENSE').write_bytes((br/'temp/ng/LICENSE').read_bytes())
(d/'stock.hh').write_text(ref)
(d/'fast.hh').write_text(trial)
(d/'metadata.hh').write_text(aux)
opts=['-std=c++20','-fwrapv','-O2','-I'+str(d)]
if os.environ.get('SAN'):opts+=['-fsanitize=undefined,address','-fno-sanitize-recover=all','-g','-O1']
exe=d/('san' if os.environ.get('SAN') else 'test')
subprocess.run([os.getenv('CXX','c++'),*opts,base/'stress.cc','-o',exe],check=True)
print('mode,mutation,controls,updates,miss,stale,ambiguous,late,nohit,solo,pair,installs,forced_swaps,probes,maxQ,checks,first_diff')
for mode,mut,n in [('cold','none',55000),('loops','none',55000),('alias','none',55000),('forge','none',4500),('forge','forgot_dirty',40),('forge','lost_rng',40),('forge','active_path',40)]:
    r=subprocess.run(['nice','-n','15',exe,mode,mut,str(n)],capture_output=True,text=True)
    if r.returncode:raise RuntimeError(r.stderr[-1700:])
    line=r.stdout.strip()
    changed=line.split(',')[-1]!='equal'
    assert changed==(mut!='none'),line
    print(line,flush=True)
