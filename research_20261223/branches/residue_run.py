from fold_screen import *
def compile_case():
 fresh()
 d=ROOT/'temp/residue';d.mkdir(exist_ok=True)
 (d/'seznec_cbp2025.h').write_text(adjust(fresh(),'wide'))
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 source=Path('ng.cc').read_text()
 for a,b in [
    ('static CBP2025 ng_reference;', '#include "residue.hh"\nstatic CBP2025 ng_reference;'),
    ('    if(e.type!=COND){','    archive::audit.record(ng_reference.active_hist,pc,e.type!=COND||e.taken,target);if(e.type!=COND){'),
    (' printf("%s,', ' archive::audit.emit(name);printf("%s,')]:
    assert source.count(a)==1
    source=source.replace(a,b)
 (d/'test.cc').write_text(source)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 for name,src in [('case','residue_case.cc'),('trial',d/'test.cc')]:
    subprocess.run([os.getenv('CXX','c++'),'-DUNTOUCHED','-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.','-I'+str(d),src,'-lz','-llzma','-lzstd','-o',d/name],check=True)
 return d
def main():
 d=compile_case()
 r=subprocess.run([d/'case'],capture_output=True,text=True)
 if r.returncode:raise RuntimeError(r.stderr[-1200:])
 (ROOT/'residue_case.csv').write_text(r.stdout)
 with (ROOT/'residue_trace.csv').open('w') as f:
   print('trace,steps,checks,folds,errors,digest',file=f)
   for ds in ('server','gtrace_v2','spec26','spec','cbp0_0'):
      refs={r['trace']:r for r in csv.DictReader(open('fold-P-'+ds+'.csv')) if int(r['mode'])==0}
      for name,path,width,count,sig,total,first in series(ds):
         if name not in refs:continue
         cmd=[d/'trial',path,name,*map(str,[width,count,first,1,64,2 if width else 0,-1,0])]
         r=subprocess.run(cmd,capture_output=True,text=True)
         if r.returncode:raise RuntimeError(r.stderr[-1200:])
         info=[x for x in r.stderr.splitlines() if x.startswith('PACKED,')][0]
         row=r.stdout.strip().split(',')
         assert row[7]==refs[name]['miss'] and row[-1]==refs[name]['digest']
         print(info[7:],row[7],row[-1],sep=',',file=f,flush=True)
         print(info,flush=True)
if __name__=='__main__':main()
