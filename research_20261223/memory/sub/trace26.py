from pair import *
def study26(cases,controls):
  cfg=os.getenv('CFG','1C.fullBW.nopref')
  assert os.getenv('WATCH_NO_RQ')=='1'
  with tempfile.TemporaryDirectory(dir=HERE.parent/'.build',prefix='width.') as d:
     tmp=Path(d);exe=build(tmp,cfg)
     home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
     for src in ['score.cc','ranges.cc','width.cpp']:
        subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-I'+home+'/include','-L'+home+'/lib',HERE/src,'-lzstd','-o',tmp/(src.split('.')[0])],check=True)
     writer=None
     for r in csv.DictReader((ROOT/'inputs/spec26_prefix.csv').open()):
        case=r['name'];p=ROOT/'scratch/traces/spec26'/r['path']
        if cases and not any(case.startswith(s) for s in cases):continue
        assert digest(p)==r['sha256']
        subprocess.run([tmp/'width',p,tmp/'raw.trace',tmp/'meta',tmp/'payload'],check=True)
        for control in controls:
           row,log=run(tmp,exe,case,'raw',cfg,0,*control)
           if not any(control):log.rename(tmp/'anchor');log=tmp/'anchor'
           for binary,args in [('score',[tmp/'anchor',log]),('ranges',[tmp/'payload',tmp/'anchor'])]:
              metrics=subprocess.check_output([tmp/binary,*args],text=True,env=dict(os.environ,WATCH_WIDTH=str(tmp/'meta'))).splitlines()
              row.update({key:int(val) for key,val in (line.split() for line in metrics)})
           assert row['seen']>=row['focus']
           if not writer:
              writer=csv.DictWriter(sys.stdout,fieldnames=row.keys(),lineterminator='\n');writer.writeheader()
           writer.writerow(row);sys.stdout.flush()
if __name__=='__main__':
    arms=[tuple(map(int,k.split('.'))) for k in os.getenv('ARMS','0.0.0,1.2.0,14.2.0').split(',')]
    study26(sys.argv[1:],arms)
