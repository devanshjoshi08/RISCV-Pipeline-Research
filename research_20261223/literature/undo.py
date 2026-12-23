from pathlib import Path
import os, subprocess, csv, hashlib

here = Path(__file__).resolve().parent
os.chdir(here)
Path('.work').mkdir(exist_ok=True)
root = Path(os.environ.get('SIMROOT','/tmp/tc-slices.EDxG2BWK')) / 'modern/pipA'
subprocess.run(['c++','-O3','-std=c++20','undo.cc','-lz','-o','.work/undo'],check=True)
fields='case cycles writes covered live any small ea pin extra exact same same_extra same_load same_post eq eq_extra gap narrow32 ea32 retired'.split()
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20), b''): h.update(b)
    return h.hexdigest()

with open('.work/undo.csv','w') as out:
    print(','.join(fields + ['trace_sha256','times_sha256']), file=out)
    for family in ['compress','fp','infra','int','media','web']:
        case = 'a_'+family
        trace = Path('../scratch/traces/cbp') / (family+'_0_0.gz')
        times = root / case / 'timing.bin'
        line = subprocess.check_output(['.work/undo',trace,times,case], text=True).strip()
        print(line,digest(trace),digest(times),sep=',',file=out,flush=True)
        row=dict(zip(fields,line.split(',')))
        print(case,*[f'{k}={int(row[k])/int(row["live"]):.3f}' for k in 'any small extra pin same_extra eq_extra narrow32 ea32'.split()],flush=True)
