from pathlib import Path
import os,hashlib,csv,subprocess
fields='case packed K cap delay phase queue outstanding'.split()+[f'{p}_{s}' for p in ('all','bad') for s in 'n hit merge read wait wait1 wait2 r64 r128 r256 h128 ref served extra slow'.split()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','bound.cc','-lz','-llzma','-lzstd','-o','temp/bound'],check=True)
 with open('bound.csv','w') as f:
    print(*fields,sep=',',file=f)
    for row in csv.DictReader(open('../audit/stream_hashes.csv')):
       name=row['trace']
       src=Path(f'../scratch/traces/cbp/{name}.gz')
       st=Path(f'../audit/pip_streams/pip.{name}.policy2.bin')
       assert sha(src)==row['input'] and sha(st)==row['sha256']
       r=subprocess.run(['temp/bound',src,st,name],capture_output=True,text=True)
       if r.returncode:raise RuntimeError(r.stderr[-600:])
       for line in r.stdout.strip().splitlines():
          x=dict(zip(fields,line.split(','),strict=True))
          assert x['all_n']==row['roi_branches'] and x['bad_n']==row['roi_errors']
          print(line,file=f)
       f.flush();print(name,flush=True)
if __name__=='__main__':main()
