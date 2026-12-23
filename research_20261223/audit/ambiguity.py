import csv,hashlib,os,pathlib,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Deval_reference','-fwrapv','-I'+home+'/include','-I../branches','-I../frontier/cross/.stage','ambiguity.cc','-L'+home+'/lib','-llzma','-lzstd','-lz','-o','ambiguity'],check=True)
print('name,role,bits,loads,late,raw,path,known,unknown,knownRaw,knownPath,mismatch,eligible,unchanged,agree,win,rawWin,pathWin,verified,lag,bad,pure,nonzero,far,strictWin',flush=True)
for item in csv.DictReader(open(root/'inputs/spec26_prefix.csv')):
    path=root/'scratch/traces/spec26'/item['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
    print(item['name'],file=sys.stderr,flush=True)
    subprocess.run(['./ambiguity',path,item['name']],env=dict(os.environ,SP_ENGINE='1',WA_CACHE='2'),check=True)
