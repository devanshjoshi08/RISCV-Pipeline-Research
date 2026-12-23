from tiles_run import *
import gzip
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--windows',default='ab')
 p.add_argument('--profiles',nargs='+',default=['tage','pip'])
 p.add_argument('--warmup',type=int,default=800000)
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 exe=a.exe or stage('rhythm_pair')
 sim=Path(os.getenv('SIMROOT','/tmp/tc-slices.EDxG2BWK'))/'modern/pipA'
 for base in a.profiles:
  prefix=f'pairs-{base}-{a.windows}-{a.warmup}'
  with gzip.open(ROOT/(prefix+'.csv.gz'),'wt') as fo, (ROOT/(prefix+'-summary.csv')).open('w') as log:
   print('name,model,pc,n,base,taken,win,start,rank,projected,source,src_direction,source_count,ended,conf',file=fo)
   print('name,model,total,base,flip,n2,n4,n16,same,hit,near,unseen,offers,raw_good,raw_bad,wins,losses,endpoint,transfer',file=log)
   for w in a.windows:
    for case,path,*_ in series('cbp0_'+str('ab'.index(w))):
     if base=='pip':path=sim/(w+'_'+case.split('_')[0])/'timing.bin'
     cmd=[exe,path,str(int(base=='pip')),str(a.warmup),case,str(int(base=='tage0'))]
     rows=subprocess.check_output(cmd,text=True).strip().splitlines()
     for r in rows:
      if r.startswith('S,'):print(r[2:],file=fo)
      else:print(r,file=log)
     print(base,case,len(rows),flush=True)
     fo.flush();log.flush()
if __name__=='__main__':main()
