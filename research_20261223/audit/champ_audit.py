#!/usr/bin/env python3
"""Single-worker reparse of local ChampSim prefixes with archived checksums and causal labels."""
import argparse,csv,ctypes as c,hashlib,lzma,subprocess,tempfile,sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
FIELDS = ('marked_branches writes_ip marked_no_ip writes_ip_unmarked taken_unmarked loads multi_loads stores multi_stores '
          'load_store_same_inst same_pc_as_prev same_pc_with_memory not_taken_noncond cond_no_flags cond_unmarked warmup_cond '
          'taken_cond invalid_fallthrough conditionals sites pc_collisions unstable_successors mixed_sites same_target_sites '
          'sites_lt16 static_minority_errors hottest_site_count').split()
def rows(path):
    with path.open() as f:return list(csv.DictReader(f))
def check(ok,msg):
    if not ok: raise ValueError(msg)
def digest(x):return hashlib.sha256(x).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--rsd',type=Path,default=Path('/tmp/rsd-e18'))
    p.add_argument('--tc',type=Path,default=Path('/tmp/rsd-tc.63vJe9Ee/regions'))
    p.add_argument('--sets',nargs='+',default=['spec','late','regions'])
    a=p.parse_args()
    folders={'spec':(a.rsd/'spec',a.rsd/'specbranches'),'late':(a.rsd/'late',a.rsd/'latebranches'),'regions':(a.tc/'data',a.tc/'branches')}
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        lib=Path(tmp)/'audit.so'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-shared','-fPIC',HERE/'champ_audit.cpp','-o',lib],check=True)
        audit=c.CDLL(str(lib)).audit
        audit.argtypes=[c.c_char_p,c.c_int,c.c_char_p,c.c_int,c.POINTER(c.c_uint64)]
        audit.restype=c.c_int
        w=csv.writer(sys.stdout,lineterminator='\n')
        w.writerow(['set','trace','sha256','raw_sha256','br_sha256']+FIELDS)
        seen=set()
        for group in a.sets:
            raw,br=folders[group]
            files=rows(raw/'sources.csv')
            m={r['program']:r for r in rows(br/'manifest.csv')}
            check(m.keys()=={r['program'] for r in files},group)
            for row in files:
                name=row['program']
                mt=m[name]
                data=(raw/(name+'.xz')).read_bytes()
                check(len(data)==int(row['bytes']) and digest(data)==row['sha256'],name)
                check(row['file'] not in seen, ('duplicate',name))
                seen.add(row['file'])
                n=3000000
                src=lzma.LZMADecompressor().decompress(data,max_length=64*n)
                cond=(br/(name+'.br')).read_bytes()
                check(len(src)==64*n and digest(src)==mt['raw_sha256'] and digest(cond)==mt['br_sha256'],name)
                check(len(cond)==9*int(mt['conditionals']),name)
                counts=(c.c_uint64*len(FIELDS))()
                code=audit(src,n,cond,len(cond),counts)
                check(code==0,(name,code))
                check([counts[i] for i in (15,18,19,20)]==[int(mt[k]) for k in ('warmup','conditionals','sites','collisions')],name)
                w.writerow([group,row['file'],row['sha256'],mt['raw_sha256'],mt['br_sha256'],*counts])
                sys.stdout.flush()
                del src,cond,data
            print(f'Validated {len(files)} {group} traces',file=sys.stderr)
if __name__=='__main__':main()
