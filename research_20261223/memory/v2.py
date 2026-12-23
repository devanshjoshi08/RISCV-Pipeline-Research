#!/usr/bin/env python3
import argparse,csv,hashlib,pathlib,subprocess
D=pathlib.Path(__file__).resolve().parent
def files(path,verify=False):
    for r in csv.DictReader((D.parent/'inputs'/path).open()):
        folder='spec26_phase2' if path=='spec26_phase2.csv' else 'spec26'
        p=D.parent/'scratch/traces'/folder/r['path']
        if verify and hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:raise ValueError(p)
        yield r['name']+'='+str(p)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--verify',action='store_true')
    p.add_argument('--manifest',default='spec26_prefix.csv')
    p.add_argument('exe');p.add_argument('args',nargs='*')
    a=p.parse_args()
    subprocess.run([str(D/'.build'/a.exe),*a.args,*files(a.manifest,a.verify)],check=True)
