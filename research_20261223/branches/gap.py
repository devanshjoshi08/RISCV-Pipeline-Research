from bound import sha
from pathlib import Path
import os,csv,subprocess
columns='case taken window n forward stationary prior arm reach alive clean noload zero single flat none sloppy live0 noctrl tiny sumgap sumwin vec noname nohazard'.split()
def main():
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-I'+p+'/include','-L'+p+'/lib','gap.cc','-lz','-llzma','-lzstd','-o','temp/gap'],check=True)
 site=Path('gap_sites.csv');site.write_text('case,pc,taken,n,arm,alive,clean,zero\n')
 with open('gap.csv','w')as f:
    print(*columns,sep=',',file=f)
    for r in csv.DictReader(open('../audit/stream_hashes.csv')):
       name=r['trace']
       src=Path(f'../scratch/traces/cbp/{name}.gz');st=Path(f'../audit/pip_streams/pip.{name}.policy2.bin')
       assert sha(src)==r['input']and sha(st)==r['sha256']
       data=subprocess.run(['temp/gap',src,st,name,site],capture_output=True,text=True)
       if data.returncode:raise RuntimeError(data.stderr[-900:])
       rows=[dict(zip(columns,line.split(','),strict=True)) for line in data.stdout.strip().splitlines()]
       assert len(rows)==20
       assert sum(int(z['n'])for z in rows if z['window']=='0')==int(r['roi_errors'])
       print(data.stdout,end='',file=f);f.flush();print(name,flush=True)
if __name__=='__main__':main()
