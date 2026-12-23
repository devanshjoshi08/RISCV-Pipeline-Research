from pair import *
def sim(cases):
   cfg=os.getenv('CFG','1C.fullBW.nopref')
   controls=[tuple(map(int,k.split('.'))) for k in os.getenv('ARMS','0.0.0,1.2.0').split(',')]
   tmp=Path(os.getenv('CAUSAL_TMP',HERE.parent/'.build/causal')).resolve();tmp.mkdir(exist_ok=True)
   exe=build(tmp,cfg)
   home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
   subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-I'+home+'/include','-L'+home+'/lib',HERE/'width.cpp','-lzstd','-o',tmp/'width'],check=True)
   writer=None
   phase,filename,code=('spec26_phase2','spec26_phase2.csv','p2.') if os.getenv('PHASE2') else ('spec26','spec26_prefix.csv','')
   levels=list(map(int,os.getenv('CAUSAL_LEVELS','0').split(',')))
   if any(levels):
       subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-I'+home+'/include','-L'+home+'/lib',HERE/'causal.cpp','-lzstd','-lz','-o',tmp/'check'],check=True)
   for r in sorted(csv.DictReader((ROOT/'inputs'/filename).open()),key=lambda r:cases.index(r['name'][:3]) if r['name'][:3] in cases else 999):
      case=r['name'];p=ROOT/'scratch/traces'/phase/r['path']
      if cases and case[:3] not in cases:continue
      assert digest(p)==r['sha256']
      subprocess.run([tmp/'width',p,tmp/'raw.trace',tmp/'meta',tmp/'payload'],check=True)
      if any(levels):
          env=dict(os.environ,WATCH_EMIT=str(tmp/'causal.bin'))
          subprocess.run([tmp/'check',p,'-','1',case],env=env,stdout=subprocess.DEVNULL,check=True)
          os.environ['WATCH_EDGES']=str(tmp/'causal.bin')
      for causal in levels:
        os.environ['WATCH_CAUSAL']=str(causal)
        for control in controls:
          log=tmp/'stages';os.environ['WATCH_STAGES']=str(log)
          row,tmpfile=run(tmp,exe,case,'raw',cfg,0,*control)
          denom=code+case[:3]+'.'
          if any(levels):
             denom+=str(causal)+'.';row['causal']=causal
          denom+='.'.join(map(str,control))
          dest=tmp/(denom+'.gz')
          with log.open('rb') as f,dest.open('wb') as g:
             with gzip.GzipFile(filename='',fileobj=g,mode='wb',compresslevel=1,mtime=0) as z:
                while b:=f.read(1<<20):z.write(b)
          row['stage_digest']=digest(log)
          log.unlink();tmpfile.unlink()
          if not writer:
             writer=csv.DictWriter(sys.stdout,fieldnames=row.keys(),lineterminator='\n');writer.writeheader()
          writer.writerow(row);sys.stdout.flush()
   for p in ('raw.trace','meta','payload','events'):(tmp/p).unlink()
if __name__=='__main__':sim(sys.argv[1:])
