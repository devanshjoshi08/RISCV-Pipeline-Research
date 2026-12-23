from pathlib import Path
import sys,csv,subprocess,hashlib,time
base=Path(__file__).resolve().parent
dest=base/(sys.argv[1] if len(sys.argv)>1 else 'native.csv')
modes=list(map(int,sys.argv[2:])) or [1,0,2]
tmp=dest.with_suffix('.csv.tmp');h=None;t=time.monotonic()
with tmp.open('w') as f:
 for mode in modes:
  for r in csv.DictReader((base/'graphs.csv').open()):
    graph=r['graph'];p=base/'.tmp'/(graph+'.txt.gz')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
    sample={'cit-HepPh':1,'web-Stanford':4,'soc-pokec-relationships':128}[graph]
    v=subprocess.run([base/'native',p,graph,str(sample),str(mode),'5'],check=True,capture_output=True,text=True)
    header,rows=v.stdout.split('\n',1)
    if not h:h=header;print(h,file=f)
    assert h==header and rows.strip()
    f.write(rows);f.flush()
    print(round(time.monotonic()-t,2),mode,graph,flush=True)
tmp.replace(dest)
