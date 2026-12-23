from pathlib import Path
from run import inputs,here
import subprocess,os,sys,csv,time
out=here/'ports.csv.tmp'
started=time.monotonic()
with out.open('w') as f,(here/'sites.csv.tmp').open('w') as sites:
    refs={}
    for csvpath in ['permute.csv','permute_next.csv']:
        for row in csv.DictReader((here/csvpath).open()):refs[row['name'],row['latency']]=row
    for origin in ['cbp','cbp_extra']:
        for p,name,n in inputs(origin,'*'):
            if not (name.startswith('media') or name.startswith('int_5')) or name.endswith('_2'):continue
            print(name,round(time.monotonic()-started,1),flush=True)
            args=[here/'permute',p,name,str(n)]
            for vp,sp,fs in [(0,0,0),(2,1,0),(2,1,1),(2,2,0),(4,2,0),(4,2,1)]:
                env=dict(os.environ,VPORTS=str(vp),SPORTS=str(sp),FUSE=str(fs))
                r=subprocess.check_output(args,text=True,env=env)
                if not vp:
                    for row in csv.DictReader(r.splitlines()):assert all(row[k]==v for k,v in refs[name,row['latency']].items())
                if not f.tell():f.write(r)
                else:f.write(r.split('\n',1)[1])
                f.flush()
            r=subprocess.check_output([*args,'sites'],text=True)
            sites.write(r if not sites.tell() else r.split('\n',1)[1])
out.replace(here/'ports.csv')
(here/'sites.csv.tmp').replace(here/'sites.csv')
