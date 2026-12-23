"""Cross-check independent raw-stream simulation against committed summary CSVs."""
from pathlib import Path
import os,csv,subprocess,tempfile,sys,hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def read(file):
    with file.open() as f:return list(csv.DictReader(f))
def pairs(line):
    def cast(x):return int(x,0) if x.isdigit() else x
    return {k:cast(v) for k,v in (word.split('=') for word in line.split())}
def check(eq,*ctx):
    if not eq:raise ValueError(ctx)
def verify(rows,ref,census):
    fields='instructions taken discontinuities taken_implicit marked_no_ip ip_unmarked nt_gaps repeat_nontaken jmp ijmp cond call icall ret other none'
    for key in fields.split():check(rows[0][key]==int(census[key]),census['name'],key,rows[0][key],census[key])
    for a in ref:
        if int(a['policy'])>2:continue
        mode='l1_512' if int(a['l1'])==512 else 'base'
        x,y=sorted([v for v in rows if v['mode']==mode and v['policy']==int(a['policy'])],key=lambda v:v['kernel'])
        for key,val in a.items():
            if key in {'trace','l1','l2','policy'}:continue
            trial=y['miss'] if key=='kernel' else y['hit'] if key=='kernel_hit' else x[key] if key=='measured' else x[key]+y[key]
            check(trial==int(val),a['trace'],a['l1'],a['policy'],key,trial,val)
def main():
    census={r['name']:r for r in read(ROOT/'frontend/server_census.csv')}
    ref=read(ROOT/'frontend/server_placement.csv');out=None
    with tempfile.TemporaryDirectory(dir=HERE) as d:
        exe=Path(d)/'run'
        subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-Wall','-Wextra','-O3',HERE/'btb_audit.cpp','-o',exe,'-lz'],check=True)
        for r in read(ROOT/'inputs/server_prefix.csv'):
            name=r['name'];f=ROOT/'scratch/traces/server'/r['path']
            check(hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'],name)
            rows=[pairs(line) for line in subprocess.check_output([exe,f,'4000000'],text=True).splitlines()]
            verify(rows,[a for a in ref if a['trace']==name],census[name])
            if out is None:
                out=csv.DictWriter(sys.stdout,fieldnames=['name']+list(rows[0]),lineterminator='\n')
                out.writeheader()
            for row in rows:out.writerow(dict(name=name,**row))
            sys.stdout.flush()
            print('verified',name,file=sys.stderr)
if __name__=='__main__':main()
