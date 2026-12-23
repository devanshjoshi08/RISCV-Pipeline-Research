from ng_source import fresh,adjust,patch,stage
from ng_run import series,ROOT,cols
from pathlib import Path
import argparse,csv,subprocess,os,re
directory=ROOT/'temp/fold_screen'
fields=cols+',base,provider,longest,tage,tsc'
variants=['orig','direct','tag','both','moved','thin']
def inject(st):
 st='namespace folding{inline int variant=0;}\n'+st
 # Direct uses a full XOR of the 23-bit folded history instead of
 # reducing a second time. Moved keeps the original index density.
 edits=[
 ('      ch_i[bank].comp ^ (ch_i[bank].comp>> logg) ^', '''      ((folding::variant==1 || folding::variant==3)?ch_i[bank].comp:
        folding::variant==4?ch_i[bank].comp>>13:
        ch_i[bank].comp ^ (ch_i[bank].comp>>logg)) ^'''),
 ('    return (X);','''    if(!folding::variant){
        unsigned old=ch_i[bank].comp;
        unsigned tmp=old^(old>>10);
        assert(LOGG==10 && !((old^tmp^(tmp>>10)^(tmp>>20))&1023));
    }
    return (X);'''),
 ('    tag ^= ch0[bank].comp ^ (ch1[bank].comp << 1);','''    unsigned t=ch1[bank].comp;
    if(folding::variant==2||folding::variant==3)t=((t<<6)|(t>>8))&16383;
    tag ^= ch0[bank].comp ^ (t << 1);''')]
 for a,b in edits:
    assert st.count(a)==1,(a,st.count(a))
    st=st.replace(a,b)
 return st
def make():
 directory.mkdir(exist_ok=True,parents=True)
 code=inject(patch(adjust(fresh(),'wide')))
 (directory/'patched.h').write_text(code)
 (directory/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 code=Path('ng.cc').read_text()
 edits=[
 ('gate::mode=mode;', '''folding::variant=mode;gate::mode=0;
 if(mode==5)for(int h=1;h<=NHIST;h++)ng_reference.active_hist.ch_i[h].init(m[h],10,h-1);
 int baseline=0,bank=0,lm=0,raw=0,initial=0;'''),
 ('    ng_reference.history_update(','''    if(e.n>=first){
       baseline+=(HitBank==0);bank+=HitBank;
       lm+=LongestMatchPred!=e.taken;raw+=tage_pred!=e.taken;initial+=predTSC!=e.taken;
    }
    ng_reference.history_update('''),
 ('%llx\\n",name','%llx,%d,%d,%d,%d,%d\\n",name'),
 ('long long)checksum);','long long)checksum,baseline,bank,lm,raw,initial);')]
 for a,b in edits:
    assert code.count(a)==1,(a,code.count(a))
    code=code.replace(a,b)
 (directory/'fold_screen.cc').write_text(code)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.',directory/'fold_screen.cc','-lz','-llzma','-lzstd','-o',directory/'trial'],check=True)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--match',default='.')
 p.add_argument('--label',required=True)
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--modes',nargs='+',choices=variants,default=variants)
 p.add_argument('--start',type=int,default=-1)
 p.add_argument('--stop',type=int,default=0)
 p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 if not a.reuse:make()
 mask=sum(1<<variants.index(x) for x in a.modes)
 assert mask&1
 for ds in a.datasets:
  with (ROOT/f'fold-{a.label}-{ds}.csv').open('w') as fo:
   w=csv.DictWriter(fo,fieldnames=fields.split(','));w.writeheader()
   for case,path,width,count,sig,total,first in series(ds):
    if not re.search(a.match,case):continue
    shift=2 if width else 0
    cmd=[directory/'trial',path,case,*map(str,[width,count,first,mask,a.delay,shift,a.start,a.stop])]
    res=subprocess.run(cmd,capture_output=True,text=True)
    if res.returncode:raise RuntimeError(str(cmd)+'\n'+res.stderr[-1024:])
    rows=[dict(zip(fields.split(','),r.split(','),strict=True)) for r in res.stdout.strip().splitlines()]
    assert len(rows)==mask.bit_count()*(a.stop-a.start)
    for r in rows:
      if r['mode']=='0':assert r['miss']==r['ref'] and not int(r['changed'])
      w.writerow(r)
    fo.flush();print(ds,case,*[r['miss'] for r in rows],flush=True)
if __name__=='__main__':main()
