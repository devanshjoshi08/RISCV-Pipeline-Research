from pathlib import Path
import os,subprocess,csv,sys,hashlib
root=Path(__file__).resolve().parents[2]
d=root/'literature/.work/inline'
d.mkdir(exist_ok=True,parents=True)
subprocess.run([os.getenv('CXX','c++'),'-O3','-Wall','-Wextra','-std=c++20',root/'literature/inline/post.cc','-o',d/'post'],check=True)
print('suite,name,roi,width,packets,gaps,calls,rets,match,tail,leaf,one,only,direct,resume,shortpair,forecast,good,recall,paired,'+','.join(f'{k}{i}' for i in (1,4,8,16) for k in ('gen','tails','stack','extra','beyond16')))
for suite in ('server','gtrace_v2','spec26'):
    for r in csv.DictReader((root/f'frontend/{suite}_census.csv').open()):
        p=root/f'scratch/edges/{suite}'/(r['name']+'.edge')
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['edge_sha256']
        s=subprocess.check_output([d/'post',p,r['name'],r['instructions'],str(int(suite.startswith('gtrace')))],text=True)
        for line in s.splitlines():print(suite+','+line)
