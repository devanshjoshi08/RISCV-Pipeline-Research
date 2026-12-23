"""Check reference arithmetic on a bounded trace and report unique diagnostics."""
from ng_source import build,directory,root
from tiles_run import series
import csv, pathlib, subprocess
def main():
 case,path,width,count,*_=next(series('server'))
 with (root/'ng_san.csv').open('w') as f:
  writer=csv.writer(f)
  writer.writerow(['variant','trace','n','exit','errors','digest','diagnostic'])
  for v in ['native','mod32','wide']:
   build(v,san=True)
   cmd=[directory(v)/'san',path,case,width,100000,0,1,0,2,-1,0]
   r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
   (root/f'temp/ng/san-{v}.log').write_text(r.stderr)
   diag=[line.split('seznec_cbp2025.h:')[-1] for line in r.stderr.splitlines() if 'runtime error:' in line]
   assert not r.returncode,(cmd,r.stderr[-500:])
   row=r.stdout.strip().split(',')
   writer.writerow([v,case,100000,r.returncode,row[7],row[-1],' | '.join(diag)])
   print(v,row[7],*diag,flush=True)
if __name__=='__main__':main()
