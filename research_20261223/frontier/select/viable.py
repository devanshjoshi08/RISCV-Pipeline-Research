"""Export exactly the mask bits from the independent parent implementation."""
import os,hashlib,csv,subprocess,io
from pathlib import Path
os.environ['VECLIB_MAXIMUM_THREADS']='1'
work=Path('.').resolve()
source=Path('../../envelope/test.cc').read_text()
print('source',hashlib.sha256(source.encode()).hexdigest())
a=source.index('            stats<<s')
b=source.index('\n        }\n    }\n};',a)
s=source[:a]+'''            stats<<s<<','<<d<<','<<scope<<','<<guarded;
            for(int j : {COND,JOINT}){stats<<',';for(int v:alive[j])stats<<v;}
            stats<<'\\n';
'''+source[b:source.index('int main(')]+'''
int main(int argc,char**argv){
    Archive x;x.open(argv[1],argv[2],stoi(argv[3]));
    ofstream out(argv[4]);
    for(int s=0;s<16;s++){
        x.next(s);x.prepare(s);
        for(int d=0;d<16;d++)x.trial(s,d,{},out);
    }
}
'''
Path('cache/mask.cc').write_text(s)
subprocess.run(['c++','-O3','-ffp-contract=off','-std=c++20','cache/mask.cc','-framework','Accelerate','-o','cache/mask'],check=True)
for model in ('smol','qwen'):
 for exit in ('early','late'):
  for w in (2,4):
   tag=f'{model}_{exit}_{w}';path=work/f'cache/{tag}.mask'
   subprocess.run([work/'cache/mask',model,exit,str(w),path],cwd='../..',check=True)
   raw=list(csv.reader(path.open()))
   rows=list(csv.DictReader(open('../../envelope/'+tag+'.csv')))
   assert len(raw)==len(rows)==16*16*3*2
   for m,r in zip(raw,rows):
    assert m[:4]==[r[k] for k in ('sid','draw','scope','guard')]
    for j,key in enumerate(('cond','joint')):
     assert m[j+4].count('1')==int(r[key])
   print(tag,len(raw),hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
