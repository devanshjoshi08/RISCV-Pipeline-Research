from tiles_run import *
import gzip,struct
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--windows',nargs='+',default=['web_0_0','web_1_0','web_2_0'])
 p.add_argument('--warmup',type=int,default=400000)
 p.add_argument('--lag',type=int,default=2)
 p.add_argument('--exe',type=Path)
 p.add_argument('--tag',default='web')
 a=p.parse_args()
 exe=a.exe or stage('rhythm_fixed')
 sim=EX/'audit/pip_streams'
 prefix=f'fixed-pip-{a.tag}-{a.warmup}-{a.lag}'
 manifest={Path(row['path']).stem:row for row in csv.DictReader((EX/'inputs/cbp_windows.csv').open())}
 with gzip.open(ROOT/(prefix+'.csv.gz'),'wt') as fo, (ROOT/(prefix+'-summary.csv')).open('w') as log:
   print('name,model,pc,n,base,taken,win,start,rank,projected,source,src_direction,source_count,ended,conf,src_issue,src_ready,issue,ready,unseen',file=fo)
   print('name,model,total,base,flip,n2,n4,n16,same,hit,near,unseen,offers,raw_good,raw_bad,wins,losses,endpoint,transfer',file=log)
   for case in a.windows:
     path=sim/f'pip.{case}.policy2.bin'
     assert path.stat().st_size==24*int(manifest[case]['conditional'])
     cmd=[exe,path,str(a.warmup),case,str(a.lag)]
     rows=iter(subprocess.check_output(cmd,text=True).strip().splitlines())
     for r in rows:
      if r.startswith('S,'):
       t=next(rows);assert t.startswith('T,')
       print(r[2:]+t[1:],file=fo)
      else:print(r,file=log)
     print(case,sha(path),flush=True)
     fo.flush();log.flush()
if __name__=='__main__':main()
