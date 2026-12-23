from tiles_run import *
from event_stage import patch
def edit(code):
 code=patch(code)
 lo=code.index('            erng::notice(')
 code=code[:lo]+'            enforce::observe(PC,resolveDir,GI,GTAG,NOSKIP,pred_taken!=resolveDir,LowConf);\n'+code[lo:]
 lo=code.index('            if (ALLOC)\n',lo)
 hi=code.index('                TICK +=',lo)
 c=code[lo:hi]
 assert c.count('if (NOSKIP[i])')==c.count('NA++;')==2
 c=c.replace('int T = NNN;','enforce::enter();int T = NNN;').replace('if (NOSKIP[i])','if (NOSKIP[i]&&enforce::allow(i,gtable[i][GI[i]].u,gtable[i][GI[i]].ctr))').replace('NA++;','NA++;enforce::placed(i);')
 assert c.count('& 127) < 32)')==1
 c=c.replace('& 127) < 32)','& 127) < enforce::threshold())')
 tail=code[hi:]
 assert tail.count("TICK = 0;")>=2
 pos=tail.index("TICK = 0;",tail.index("TICK >= BORNTICK"))
 tail=tail[:pos]+"if(enforce::measured)enforce::resets++;"+tail[pos:]
 return code[:lo]+c+tail
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--remove',type=int,choices=[0,1,2],default=0)
 p.add_argument('--exe',type=Path)
 p.add_argument('--start',type=int,default=-1)
 p.add_argument('--stop',type=int,default=0)
 p.add_argument('--mask',type=int,default=61445)
 p.add_argument('--label',default='E')
 p.add_argument('--match',default='.')
 a=p.parse_args()
 def size(code):
   assert code.count('#define NBANKHIGH 20')==1
   return edit(code).replace('#define NBANKHIGH 20',f'#define NBANKHIGH {20-a.remove}')
 exe=a.exe or stage('side',edit=size)
 for ds in a.datasets:
  f=ROOT/f'rhythm-{ds}-64.csv'
  known={r['name']:r['base'] for r in csv.DictReader(f.open())} if f.exists() else {}
  g=ROOT/f'event-trial-{ds}.csv'
  alt={(r['name'],r['seed']):r['refmiss'] for r in csv.DictReader(g.open())} if g.exists() else {}
  with (ROOT/f'side-{a.label}-{a.remove}-{ds}.csv').open('w')as out:
   print('trace,seed,mode,total,ref,miss,changed,attempts,affected,banned,written,indexsum,pcs,hits,trained,replaced,sw,sp,su,resets',file=out)
   for case,path,width,count,signature,total,first in series(ds):
    if not re.search(a.match,case):continue
    cmd=[exe,path,case,*map(str,(width,count,first,a.start,a.stop,a.mask))]
    rows=subprocess.check_output(cmd,text=True).strip().splitlines()
    assert len(rows)==a.mask.bit_count()*(a.stop-a.start)
    for row in rows:
      z=row.split(',')
      assert len(z)==20
      if not a.remove and z[1]=='-1' and case in known:assert z[4]==known[case]
      if not a.remove and (case,z[1]) in alt:assert z[4]==alt[case,z[1]]
      print(row,file=out)
    out.flush()
    print(ds,case,flush=True)
if __name__=='__main__':main()
