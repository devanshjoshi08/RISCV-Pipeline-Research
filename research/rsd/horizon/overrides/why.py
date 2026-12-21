"""In a disposable build copy, log durations inside the original cost accounting."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,sys,subprocess,shutil,csv,gzip,hashlib
d=Path(__file__).resolve().parent
source,work,early,late=map(lambda x:Path(x).resolve(),sys.argv[1:])
shutil.copytree(source,work,ignore=shutil.ignore_patterns('a_*','b_*'))
p=work/'lib/uarchsim.cc'
s=p.read_text()
key='BP.update_cycles_on_wrong_path(fetch_cycle - predict_cycle);'
assert s.count(key)==1
s=s.replace(key,key+r"""
       static FILE* out=fopen("duration.txt","w");
       assert(out && is_cond_br(inst->insn_class));
       fprintf(out,"%llu %llu %llu\n",(unsigned long long)seq_no,
               (unsigned long long)inst->pc,(unsigned long long)(fetch_cycle-predict_cycle));""")
p.write_text(s)
with (work/'rebuild.log').open('wb') as f:
    subprocess.run(['make','-C','lib','-j2'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
    subprocess.run(['c++','-std=c++17','-O3','cond_branch_predictor_interface.cc','lib/libcbp.a','-lz','-o','test'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
def run(job):
    k,mode=job
    manifest='external/reader.csv' if k=='a' else 'cbp-later/inputs.csv'
    m=next(r for r in csv.DictReader((d.parents[1]/manifest).open()) if r['group']=='web')
    path=(early if k=='a' else late)/'web.gz'
    assert hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()==m['record_sha256']
    dst=work/(k+'_web_'+mode)
    dst.mkdir()
    with (dst/'sim.log').open('wb') as f:
        subprocess.run([work/'test','-E','400000',path],cwd=dst,env=dict(os.environ,SKIP=m['warmup_conditional'],POLICY=mode),stdout=f,stderr=subprocess.STDOUT,check=True)
    assert (dst/'sim.log').read_bytes()==(source/dst.name/'sim.log').read_bytes()
    print(dst.name,flush=True)
with ThreadPoolExecutor(2) as pool:list(pool.map(run,[(k,m) for k in 'ab' for m in '01']))
