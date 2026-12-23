from pathlib import Path
import os,subprocess,sys
def paths():
 for p in sorted(Path(os.getenv('SPEC26','../../scratch/traces/spec26')).glob('*.zstprefix')):
  yield p,p.name.split('.0-16')[0]
if __name__=='__main__':
 print('program,n,reads,writes,known_bytes,disagree,prior_store,store_disagree,no_width,invalid,no_dst,flags_dest,int_type',flush=True)
 for p,name in paths():
  subprocess.run(['./check',str(p),name,'2000000'],check=True)
