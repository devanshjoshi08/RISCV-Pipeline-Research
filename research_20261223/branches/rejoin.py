from metadata import one,adjust,fresh,stage,ROOT,series
from bound import sha
from pathlib import Path
import csv,os,subprocess
fields='suite case taken horizon n old immediate loop free ctrl share ctrlfree almost near broad zero stores reads unread clean noctrl single dormant noload flat checked noarm'.split()
def make():
 d=ROOT/'temp/rejoin';d.mkdir(exist_ok=True)
 (d/'seznec_cbp2025.h').write_text(adjust(fresh(),'wide'))
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 h=Path('branch_io.h').read_text()
 assert h.count('observe(in.next())')==2
 h=h.replace('observe(in.next())','observe(joins::capture(in))')
 (d/'branch_io.h').write_text('#include "rejoin.hh"\n'+h)
 s=Path('ng.cc').read_text()
 s=one(s,'    ng_reference.history_update(','    joins::ops[e.n].bad=pred!=e.taken;ng_reference.history_update(')
 s=one(s,' printf("%s,',' joins::sample(name,first);printf("%s,')
 s=one(s,' auto*base=', ' if(getenv("PIP")){joins::sample(argv[2],first);return 0;}\n auto*base=')
 (d/'trial.cc').write_text(s)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-DUNTOUCHED','-std=c++20','-O3','-fwrapv','-I'+p+'/include','-L'+p+'/lib','-I.',d/'trial.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
def cases():
 for row in csv.DictReader(open('../audit/stream_hashes.csv')):
    name=row['trace'];src=Path(f'../scratch/traces/cbp/{name}.gz');st=Path(f'../audit/pip_streams/pip.{name}.policy2.bin')
    assert sha(src)==row['input'] and sha(st)==row['sha256']
    yield 'pip',name,src,0,2400000,400000,st,int(row['roi_errors'])
 for name,path,width,count,_,_,first in series('spec26'):
    yield 'spec26',name,path,width,count,first,None,None
def main():
 d=make()
 site=Path('rejoin_sites.csv');site.write_text('case,pc,taken,n,zero,clean,ctrl,defer\n')
 refs={r['trace']:r for r in csv.DictReader(open('fold-P-spec26.csv'))if r['mode']=='0'}
 with open('rejoin.csv','w')as f:
    out=csv.DictWriter(f,fieldnames=fields);out.writeheader()
    for ds,name,path,width,count,first,st,expected in cases():
       env=dict(os.environ);env['SITE']=str(site);env.pop('PIP',None)
       if st:env['PIP']=str(st)
       cmd=[d/'trial',path,name,*map(str,[width,count,first,1,64,2 if width else 0,-1,0])]
       r=subprocess.run(cmd,capture_output=True,text=True,env=env)
       if r.returncode:raise RuntimeError(r.stderr[-1200:])
       lines=r.stdout.strip().splitlines()
       if not st:
          model=lines.pop().split(',')
          expected=int(model[7])
          if name in refs:assert model[-1]==refs[name]['digest']
       records=[dict(zip(fields,[ds]+line.split(',')[1:],strict=True))for line in lines]
       assert len(records)==12 and sum(int(x['n'])for x in records if x['horizon']=='4')==expected
       out.writerows(records);f.flush();print(ds,name,expected,flush=True)
if __name__=='__main__':main()
