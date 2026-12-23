"""Independent store occupancy simulation and calibration against a common DAG."""
from pathlib import Path
import argparse,csv,hashlib,os,subprocess,sys,tempfile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent;REF=ROOT/'frontier/writes'
CASES=('706','708','714','734','753','777')
KEYS='name mode slots rows width stores cycles blocked wait attempts paired advanced rejected busy draining src_drained dst_drained appended payload_rows split unaligned crosses32 odd split_stalls peak'.split()
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def compile_replay(t):
    exe=t/'replay'
    env=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cmd=[os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-Deval_reference','-Wno-return-type','-I'+env+'/include','-I'+str(ROOT/'branches'),'-I'+str(ROOT/'frontier/cross/.stage'),HERE/'store_check.cc','-L'+env+'/lib','-llzma','-lzstd','-lz','-o',exe]
    subprocess.run(cmd,cwd=t,check=True)
    return exe
def main():
    assert sha(HERE/'STORE_PROTOCOL.md')==(HERE/'store_protocol.sha256').read_text().split()[0]
    for line in (REF/'basic.sha256').read_text().splitlines():
        digest,filename=line.split();assert sha(REF/filename)==digest
    refs={(r['name'],r['mode']):r for r in csv.DictReader((REF/'packs.csv').open()) if r['entries']=='64'and(r['mode']=='full'or(r['mode']=='join'and r['shift']=='5'and r['depth']=='4' and r['retry']=='4'))}
    out=csv.DictWriter(sys.stdout,fieldnames=['sample','sha256']+KEYS,lineterminator='\n');out.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE)as td:
        t=Path(td);exe=compile_replay(t)
        for sample in ['prefix','phase2']:
            count=0
            for r in csv.DictReader((ROOT/'inputs'/('spec26_'+sample+'.csv')).open()):
                name=r['name']
                if name[:3]not in CASES:continue
                path=ROOT/'scratch/traces'/('spec26' if sample=='prefix'else'spec26_phase2')/r['path'];assert sha(path)==r['sha256'];count+=1
                print('testing',sample,name,file=sys.stderr,flush=True)
                text=subprocess.check_output([exe,path,name],cwd=t,text=True)
                rows=[dict(zip(KEYS,line.split(','),strict=True))for line in text.splitlines()]
                assert len(rows)==12
                for x in rows:
                    assert x['name']==name
                    if x['mode']in('raw','prototype')and x['slots']=='0':
                        y=refs[name,'full'if x['mode']=='raw'else'join']
                        for key in ('stores','cycles','blocked','wait','attempts','paired','advanced','rejected','appended'):
                            assert x[key]==y[key],(name,x['mode'],key,x[key],y[key])
                    out.writerow(dict(x,sample=sample,sha256=r['sha256']))
                sys.stdout.flush()
                print('   ',*[x['cycles']for x in rows],file=sys.stderr,flush=True)
            assert count==len(CASES),count
if __name__=='__main__':main()
