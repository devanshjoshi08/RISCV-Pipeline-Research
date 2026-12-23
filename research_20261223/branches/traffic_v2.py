from fold_screen import *
fields='case Q lag W delay recovery hidden consume burst cache group cycles events conditions misses issued wrong training predictread trainread repairread writes hit stall full trainstall repairwait conflict cancel waitwrong requests groupstart trainedconditions repairspan drop reuse localtrain current merged'.split()
def makeit():
 d=ROOT/'temp/traffic_v2';d.mkdir(exist_ok=True)
 (d/'seznec_cbp2025.h').write_text(adjust(fresh(),'wide'))
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 src=Path('ng.cc').read_text()
 for a,b in [
   ('static CBP2025 ng_reference;', '#include "traffic_v2.hh"\nstatic CBP2025 ng_reference;'),
   ('      ng_reference.TrackOtherInst(', '      traffic::trace.push_back({e.n,false,false});ng_reference.TrackOtherInst('),
   ('    ng_reference.history_update(', '    traffic::trace.push_back({e.n,true,pred!=e.taken});ng_reference.history_update('),
   (' printf("%s,', ' traffic::run(name,first);printf("%s,')]:
   assert src.count(a)==1
   src=src.replace(a,b)
 (d/'test.cc').write_text(src)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-DUNTOUCHED','-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.',d/'test.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
def main():
 d=makeit()
 with (ROOT/'traffic_v2.csv').open('w') as f:
   print(','.join(fields),file=f)
   for ds in ('server','gtrace_v2','spec26','spec','cbp0_0'):
      refs={r['trace']:r for r in csv.DictReader(open('fold-P-'+ds+'.csv')) if int(r['mode'])==0}
      for name,path,width,count,sig,total,first in series(ds):
         if name not in refs:continue
         cmd=[d/'trial',path,name,*map(str,[width,count,first,1,64,2 if width else 0,-1,0])]
         r=subprocess.run(cmd,capture_output=True,text=True)
         if r.returncode:raise RuntimeError(r.stderr[-1200:])
         lines=r.stdout.strip().splitlines()
         row=lines[-1].split(',')
         assert row[7]==refs[name]['miss'] and row[-1]==refs[name]['digest']
         for line in lines[:-1]:
            assert line.startswith('TAPSIM,')
            a=line.split(',')[1:]
            x=dict(zip(fields,a,strict=True))
            assert x['conditions']==row[5] and x['misses']==row[7],(row,x)
            assert int(x['issued'])==int(x['events'])+int(x['misses'])+int(x['wrong'])
            assert int(x['cycles'])==sum(int(x[k]) for k in ('issued','stall','full','repairwait'))
            print(*a,sep=',',file=f)
         print(name,len(lines)-1,flush=True);f.flush()
if __name__=='__main__':main()
