from pathlib import Path
import os,csv,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
def inputs(file):
 for row in csv.DictReader(open(file)):
  p=ROOT/'scratch/traces/frontier_ai'/row['path']
  assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
  yield p,row['name']
if __name__=='__main__':
 print('name,rank,pc,n,branch,back,sites,loads,stores,high,l0m,l1m,l2m,l3m,stride,regular,same,repeat,periodic,long,long_periodic,repeat_miss,w32,w64,w128,w256,w512,delta,deltac,period,periodc',flush=True)
 for p,name in inputs(sys.argv[1]):
  subprocess.run(['./survey',p,name,os.getenv('N','1500000'),os.getenv('WARM','100000')],check=True)
