from fold_screen import *
fields='case k n opp full diff strict known dir dirknown sameother'.split()
def build():
 make()
 src=(directory/'fold_screen.cc').read_text()
 edits=[
 ('static CBP2025 ng_reference;', '#include "symbol_chart.hh"\nstatic CBP2025 ng_reference;'),
 (' gate::mode=0;', ' gate::mode=0;'),
 (' int baseline=0,', ' symbols::stream.init(input.ctrl.size());int baseline=0,'),
 ('      ng_reference.TrackOtherInst(', '      symbols::stream.push(pc,true,target);ng_reference.TrackOtherInst('),
 ('    bool pred=ng_reference.predict(serial,0,pc);', '''    bool pred=ng_reference.predict(serial,0,pc);
    symbols::stream.observe(ng_reference.active_hist,pc,e.taken,pred!=e.taken,e.n>=first);
    symbols::stream.push(pc,e.taken,target);'''),
 (' printf("%s,', ' symbols::stream.dump(name,mode);printf("%s,')]
 for a,b in edits:
    if a==b:continue
    assert src.count(a)==1,(a,src.count(a))
    src=src.replace(a,b)
 (directory/'symbol_chart.cc').write_text(src)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.',directory/'symbol_chart.cc','-lz','-llzma','-lzstd','-o',directory/'symbolchart'],check=True)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+');p.add_argument('--match',default='.')
 p.add_argument('--label',required=True);p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 if not a.reuse:build()
 for ds in a.datasets:
  with (ROOT/f'symbolchart-{a.label}-{ds}.csv').open('w') as fo:
   print(','.join(fields),file=fo)
   for case,path,width,count,sig,total,first in series(ds):
    if not re.search(a.match,case):continue
    shift=2 if width else 0
    cmd=[directory/'symbolchart',path,case,*map(str,[width,count,first,1,64,shift,-1,0])]
    res=subprocess.run(cmd,capture_output=True,text=True)
    if res.returncode:raise RuntimeError(str(cmd)+'\n'+res.stderr[-1024:])
    rows=[r.split(',')[1:] for r in res.stderr.splitlines() if r.startswith('SYMBOL,')]
    assert len(rows)==31 and len(rows[0])==len(fields)
    assert rows[-3][2]==res.stdout.strip().split(',')[7]
    for r in rows:print(*r,sep=',',file=fo)
    fo.flush();print(ds,case,*rows[-3][2:],flush=True)
if __name__=='__main__':main()
