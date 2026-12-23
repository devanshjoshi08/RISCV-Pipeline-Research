import csv,hashlib,os,pathlib,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Deval_reference','-fwrapv','-I'+home+'/include','-I../branches','-I../frontier/cross/.stage','chain.cc','-L'+home+'/lib','-llzma','-lzstd','-lz','-o','chain'],check=True)

print('name,mode,cycles,loads,improved,baseFast,absorbed,eligible,identity,add,mask,shift,addreg,other',flush=True)
for manifest,folder in [('cbp_windows.csv','cbp')]:
 for item in csv.DictReader(open(root/'inputs'/manifest)):
    if int(item.get('window','0')) or int(item.get('member','0'))>2:continue
    path=root/'scratch/traces'/folder/item['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==item.get('sha256',item.get('gzip_sha256'))
    name=item.get('name',path.stem)
    print(name,file=sys.stderr,flush=True)
    subprocess.run(['./chain',path,name],env=dict(os.environ,SP_ENGINE='1',WA_CACHE='2'),check=True)
