from pathlib import Path
import csv,hashlib,os,subprocess
ROOT=Path(__file__).resolve().parent
EX=ROOT.parent
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def cases(dataset,limit=None):
    if dataset=='spec':
        root=EX/'scratch/traces/spec17/spec'
        data=Path(os.getenv('SPEC_SRC',root if root.exists() else '/tmp/rsd-e18/spec'))
        for r in csv.DictReader((EX/'audit/champ_checks.csv').open()):
            if r['set']!='spec':continue
            name=r['trace'].split('-')[0]
            path=data/(name+'.xz')
            assert sha(path)==r['sha256']
            yield name,path,64,3000000,r['sha256'],int(r['conditionals'])
    elif dataset in ('server','spec26','gtrace_v2'):
        sizes={r['name']:r for r in csv.DictReader((EX/'frontend'/(dataset+'_census.csv')).open())}
        for r in csv.DictReader((EX/'inputs'/(dataset+'_prefix.csv')).open()):
            name=r['name']
            if name not in sizes: continue
            path=EX/'scratch/traces'/dataset/r['path']
            assert sha(path)==r['sha256']
            yield name,path,512 if dataset=='spec26' else 64,int(sizes[name]['instructions']),r['sha256'],int(sizes[name]['cond'])
    elif dataset.startswith('cbp'):
        man=EX/'inputs/cbp_windows.csv'
        if not man.exists():man=EX/'scratch/cbp_interim.csv'
        member,chunk=map(int,dataset[3:].split('_'))
        for r in csv.DictReader(man.open()):
            if int(r['member'])!=member or int(r['window'])!=chunk:continue
            path=EX/'scratch/traces/cbp'/r['path']
            assert sha(path)==r['gzip_sha256']
            yield path.stem,path,0,2400000,r['record_sha256'],int(r['conditional'])
    else:raise ValueError(dataset)
