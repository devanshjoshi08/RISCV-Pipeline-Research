from tiles_run import *
import gzip
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--windows',default='ab')
 p.add_argument('--warmup',type=int,default=400000)
 p.add_argument('--lag',type=int,default=2)
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 exe=a.exe or stage('rhythm_timed')
 sim=Path(os.getenv('SIMROOT','/tmp/tc-slices.EDxG2BWK'))/'modern/pipA'
 prefix=f'timed-pip-{a.windows}-{a.warmup}-{a.lag}'
 with gzip.open(ROOT/(prefix+'.csv.gz'),'wt') as fo, (ROOT/(prefix+'-summary.csv')).open('w') as log:
   print('name,model,pc,n,base,taken,win,start,rank,projected,source,src_direction,source_count,ended,conf,src_issue,src_ready,issue,ready,unseen',file=fo)
   print('name,model,total,base,flip,n2,n4,n16,same,hit,near,unseen,offers,raw_good,raw_bad,wins,losses,endpoint,transfer',file=log)
   for w in a.windows:
    for case,path,*_ in series('cbp0_'+str('ab'.index(w))):
     path=sim/(w+'_'+case.split('_')[0])/'timing.bin'
     cmd=[exe,path,str(a.warmup),case,str(a.lag)]
     rows=iter(subprocess.check_output(cmd,text=True).strip().splitlines())
     for r in rows:
      if r.startswith('S,'):
       t=next(rows);assert t.startswith('T,')
       print(r[2:]+t[1:],file=fo)
      else:print(r,file=log)
     print(w,case,flush=True)
     fo.flush();log.flush()
if __name__=='__main__':main()
