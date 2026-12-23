"""Reproduce external nominal pivot controls from original compressed inputs."""
import csv,subprocess,sys
from pathlib import Path
from event_run import ROOT,cols,series
p=ROOT.parent/'stability'
def cases():
 for ds in ['cbp0_0','spec26','server','gtrace_v2']:
  for case,path,width,count,signature,total,first in series(ds):
    name=case if ds=='cbp0_0' else ds+'_'+case
    yield name,path,width,count
def rows(path):
 return list(csv.DictReader(path.open()))
def confirm():
 pairs=[r for r in rows(p/'pilot_pair.csv') if r['rng']=='0' and r['kind']=='4']
 votes={r['trace']:r for r in rows(p/'pilot_votes.csv') if r['rng']=='0'}
 exe=ROOT/'temp/event/event'
 count_ok=0
 with (ROOT/'event_confirm.csv').open('w') as out:
  print(cols,file=out)
  for case,path,width,count in cases():
    if case not in votes:continue
    controls=[r for r in pairs if r['trace']==case]
    assert len(controls)==3
    for c in controls:
      cmd=[exe,path,*map(str,(width,count,c['requested'],64,-1,0,17)),case]
      a=subprocess.check_output(cmd,text=True).strip().splitlines()
      assert len(a)==2
      s=dict(zip(cols.split(','),a[1].split(','),strict=True))
      for here,there in [('target','fired'),('total','n'),('refmiss','base'),('shadow','alter'),('drift','diff')]:
        assert s[here]==c[there],(case,c['requested'],here,s[here],c[there])
      count_ok+=1
      print(*a,sep='\n',file=out)
    print(case,count_ok,flush=True)
    out.flush()
 assert count_ok==27
if __name__=='__main__':confirm()
