from hidden_run import *
from pathlib import Path
fields='case mode n misp unsafe ran oldtrain train delta pollution scflip tscflip other same quiet proof saved late wide wideerr loose looseerr reads changed alt write stale writealt jobs stalejob stalequiet'.split()
def make():
 build()
 d=ROOT/'temp/rehearse';d.mkdir(exist_ok=True)
 hdr='seznec_cbp2025.h'
 source=(ROOT/'temp/hidden_source'/hdr).read_text()
 edits=[
 ('class CBP2025\n', '#include "rehearse.hh"\nclass CBP2025\n'),
 ('    if(ht::nosc&&!pred_time_predict)return pred_taken;', '    if(ht::nosc&&!pred_time_predict)return pred_taken; if(replay::start(seq_no,pred_time_predict))return pred_taken;'),
 ('    predSC = (SUMSC>=0);','    predSC = (SUMSC>=0);return replay::stamp(Pupdatethreshold[INDUPDS]+Supdatethreshold[INDUPDS0]+updatethreshold);'),
 ('int8_t ctr = tab[i][index];', 'int8_t ctr = replay::observe(tab[i][index]);'),
 ('ctrupdate (tab[i][index], taken, PERCWIDTH);','replay::write(tab[i][index]);ctrupdate (tab[i][index], taken, PERCWIDTH);')]
 for needle,after in edits:
   assert source.count(needle)==1,(needle,source.count(needle))
   source=source.replace(needle,after)
 (d/hdr).write_text(source)
 (d/'LICENSE').write_bytes((ROOT/'temp/hidden_source'/'LICENSE').read_bytes())
 src=Path('hidden.cc').read_text()
 changes=[
  ('bp.update(e.id,0,pc,','replay::truth=e.tk;replay::scoring=ht::roi;bp.update(e.id,0,pc,'),
  ('ht::print(name,label,packed);','ht::print(name,label,packed);replay::stat.dump(name);'),
  ('if(!pid){Trial t{m+64*profile,','if(!pid){replay::mode=m;Trial t{ASSERT_LOW,')]
 for needle,after in changes:
   assert src.count(needle)==1,needle
   src=src.replace(needle,after)
 (d/'rehearse.cc').write_text(src)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.','-Itemp/hidden_source',d/'rehearse.cc','-lz','-llzma','-lzstd','-o','temp/rehearse_run'],check=True)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--label',required=True);p.add_argument('--match',default='.')
 p.add_argument('--modes',nargs='+',type=int,default=[0]);p.add_argument('--lag',type=int,default=64)
 p.add_argument('--reuse',action='store_true');p.add_argument('--seed',type=int,default=-1)
 a=p.parse_args()
 if not a.reuse:make()
 for ds in a.datasets:
  with open(f'rehearse-{a.label}-{ds}.csv','w') as fp:
   print(','.join(fields),file=fp)
   for case,path,width,count,*_ in series(ds):
     if not re.search(a.match,case):continue
     cmd=['temp/rehearse_run',path,width,count,case,4096,a.lag,sum(1<<m for m in a.modes),2,a.seed,0,0,-1,-1,0]
     r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
     if r.returncode:raise ValueError((cmd,r.stderr[-1400:]))
     records=[l.split(',')[1:] for l in r.stderr.splitlines() if l.startswith('REHEARSE,')]
     assert len(records)==len(a.modes)
     totals=[]
     for z,row in zip(records,r.stdout.strip().splitlines()):
        v=dict(zip(fields[1:],map(int,z[1:])))
        assert len(z)==len(fields) and v['misp']==int(row.split(',')[12]) and v['n']==int(row.split(',')[11])
        assert v['stalequiet']==0
        print(*z,sep=',',file=fp);totals.append(v['misp'])
     print(ds,case,*totals,flush=True)
     fp.flush()
if __name__=='__main__':main()
