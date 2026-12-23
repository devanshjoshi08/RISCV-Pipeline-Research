from pathlib import Path
import hashlib,csv,os,tempfile,subprocess
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(HERE/'ZSTD_PROTOCOL.md')==(HERE/'zstd_protocol.sha256').read_text().split()[0]
ref=next(x for x in csv.DictReader((HERE.parent/'inputs/spec26_phase2.csv').open()) if x['name']=='777.zstd_r.sp1')
trace=HERE.parent/'scratch/traces/spec26_phase2'/ref['path']
assert sha(trace)==ref['sha256']
with tempfile.TemporaryDirectory(dir=HERE)as d:
    exe=Path(d)/'check'
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Deval_reference','-fwrapv','-I'+home+'/include','-I../branches','-I../frontier/cross/.stage','zstd_gate.cc','-L'+home+'/lib','-llzma','-lzstd','-lz','-o',exe],cwd=HERE,check=True)
    subprocess.run([exe,trace],env=dict(os.environ,SP_ENGINE='1',WA_CACHE='2'),cwd=d,check=True)
