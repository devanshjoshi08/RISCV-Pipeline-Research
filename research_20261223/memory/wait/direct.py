from pathlib import Path
import csv,os,subprocess,sys,random,statistics,collections
types={
'x':('x3','w3','add x3,x3,#1'),
'w':('w3','x3','add w3,w3,#1'),
'd':('d4','s4','add d4,d4,d6'),
's':('s4','d4','add v4.2s,v4.2s,v6.2s'),
'q':('q4','d4','add v4.2d,v4.2d,v6.2d'),
}
arms=['reg','store','same','other','index','mismatch','unaligned']
def generate():
   asm=[];meta=[]
   for gap in (0,5):
    for name,(register,narrow,add) in types.items():
      for arm in arms:
         i=len(meta)
         meta.append((i,gap,name,arm))
         addr='x1' if arm=='other' else 'x0,x5' if arm=='index' else 'x0'
         target=narrow if arm=='mismatch' else register
         skip='    nop\n'*gap
         ret='fmov x0,d4' if name in 'dsq' else 'mov x0,x3'
         load=f'ldr {target},[{addr}]' if arm not in ('reg','store') else 'nop'
         store=f'str {register},[x0]' if arm!='reg' else 'nop'
         asm.append(f'''.globl _direct{i}
.p2align 7
_direct{i}:
    fmov d4,x3
    fmov d6,x4
.p2align 5
1:
    {add}
    {store}
{skip}    {load}
    subs x2,x2,#1
    b.ne 1b
    {ret}
    ret''')
   functions=','.join('direct'+str(i) for i,g,t,a in meta)
   header='extern "C" {Fn '+functions+';};\nFn* probes[]={'+functions+'};\n'
   header+='struct Case {int i,g;const char* kind;const char* arm;};\nCase panel[]={\n'
   header+=',\n'.join(f'{{{i},{g},"{t}","{a}"}}' for i,g,t,a in meta)+'};\n'
   Path('.build/dclass.S').write_text('\n'.join(asm)+'\n')
   Path('.build/dclass.hh').write_text(header)
   subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-I.build','wait/direct.cc','.build/dclass.S','-o','.build/dclass'],check=True)
def stats(f):
   with f.open()as inp:rows=list(csv.DictReader(inp))
   d=collections.defaultdict(dict)
   for r in rows:
      d[r['gap'],r['kind'],r['arm']][r['rep']]=int(r['dt'])/int(r['n'])
   print('gap type',*arms,'mismatch/same_Q25 Q50 Q75')
   for gap,kind in sorted(set((g,k)for g,k,a in d)):
      g=[d[gap,kind,a]for a in arms]
      assert all(len(s)==15 for s in g)
      q=statistics.quantiles([g[5][k]/g[2][k] for k in g[2]],n=4)
      print(gap,kind,*[f'{x:.3f}'for x in [*(statistics.median(k.values()) for k in g),*q]])
if sys.argv[1]=='build':generate()
elif sys.argv[1]=='score':stats(Path(sys.argv[2]))
else:
   for seed in sys.argv[2:]:
       f=Path(sys.argv[1])/f'm5_direct_{seed}.csv'
       with f.open('w')as out:subprocess.run(['.build/dclass',seed],stdout=out,check=True)
       stats(f)
