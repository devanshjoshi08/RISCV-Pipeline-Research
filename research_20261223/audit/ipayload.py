import csv,hashlib,os,pathlib,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Deval_reference','-fwrapv','-I'+home+'/include','-I../branches','-I../frontier/cross/.stage','ipayload.cc','-L'+home+'/lib','-llzma','-lzstd','-lz','-o','ipayload'],check=True)

print('name,intel,group,visits,miss,seen,broad,direct,relative,next,ready,timely,tDirect,tRelative,tNext,timely128,tExact,tNewPage,tCold,lastTarget,near,temporal,tExtra,tExtraDirect,tExtraExact,reads,candDirect,candRelative,candNext,inDirect,inRelative,inNext',flush=True)
for manifest,folder in [('cbp_windows.csv','cbp'),('spec26_prefix.csv','spec26')]:
 for item in csv.DictReader(open(root/'inputs'/manifest)):
    if int(item.get('window','0')) or int(item.get('member','0'))>2:continue
    path=root/'scratch/traces'/folder/item['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==item.get('sha256',item.get('gzip_sha256'))
    name=item.get('name',path.stem)
    print(name,file=sys.stderr,flush=True)
    subprocess.run(['./ipayload',path,name],env=dict(os.environ,SP_ENGINE='1',WA_CACHE='2'),check=True)
