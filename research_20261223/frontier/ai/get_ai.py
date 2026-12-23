"""Representative DPC4 AI-ML gzip prefixes. No redistribution."""
from pathlib import Path
import csv,hashlib,re,sys
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'inputs'))
from get_server import get
def acquire(mib,sample):
 rows=csv.DictReader((line for line in (root/'scratch/external/dpc4.txt').read_text().splitlines() if not line.startswith('#')),delimiter='\t')
 out=csv.writer(sys.stdout,lineterminator='\n')
 out.writerow(['name','path','url','start','end','total','sha256'])
 count=0
 for row in rows:
  m=re.fullmatch(r'ai-ml/(.*)[._](\d+)\.champsimtrace\.gz',row['path'])
  if not m or int(m[2])!=sample+(m[1]=="rwkv_trace"):continue
  url='https://traces.rbera.com/dpc4/'+row['path']
  name=m[1];total=int(row['size_bytes']);length=mib<<20
  p=root/'scratch/traces/frontier_ai'/f'{name}.{sample}.0-{mib}.gzprefix'
  print(name,length,file=sys.stderr,flush=True)
  get(url,0,length,total,p)
  out.writerow([name,p.name,url,0,length,total,hashlib.sha256(p.read_bytes()).hexdigest()])
  sys.stdout.flush();count+=1
 if sample in (1,2):assert count==15,count
if __name__=='__main__':acquire(int(sys.argv[1]),int(sys.argv[2]))
