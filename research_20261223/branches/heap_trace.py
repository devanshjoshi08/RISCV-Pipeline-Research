from pathlib import Path
import os,subprocess,csv,sys
def build():
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-I'+p+'/include','-L'+p+'/lib','-I.','heap_trace.cc','-lz','-llzma','-lzstd','-o','temp/heap_trace'],check=True)
def collect(name):
 raw=Path('../scratch/traces/cbp')/(name+'.gz')
 ng=Path('temp/ng_site')/(name+'.lag64.csv')
 if not ng.is_file():subprocess.run([sys.executable,'ng_site.py',name],check=True)
 dest=Path('temp')/('heap_'+name+'.csv')
 with dest.open('w')as out:subprocess.run(['temp/heap_trace',raw,ng],check=True,stdout=out)
 if name=='int_1_0':
    labels={int(z['n']):(int(z['rank']),int(z['taken']))for z in csv.DictReader(open('../memory/.build/heap.csv'))}
    for z in csv.DictReader(dest.open()):assert labels[int(z['n'])]==(int(z['truth']),int(z['taken']))
def read(name):
 with (Path('temp')/('heap_'+name+'.csv')).open()as f:
    for r in csv.DictReader(f):yield {k:int(v)for k,v in r.items()}
def score(rows,key):
 a=[z for z in rows if z['n']>400000 and z[key]>=0]
 base=sum(z['pred']!=z['taken']for z in a);miss=sum(z[key]!=z['taken']for z in a)
 won=sum(z['pred']!=z['taken']==z[key]for z in a)
 return len(a),base,miss,won,won+miss-base,base-miss
def report(name):
 x=list(read(name));q=[z for z in x if z['n']>400000];z=[r for r in q if r['key']>=0]
 print(name,len(q),sum(a['taken']!=a['pred']for a in q),len(z),sum(a['truth']==a['key']for a in z))
 print('control coverage base errors fixes harms net')
 for key in ['pure']+[p+str(d) for d in [0,16,32,64,96,128,192,256] for p in ['need','fill']]:
    print(key,*score(x,key))
if __name__=='__main__':
 build()
 for name in sys.argv[1:] or ['int_1_0']:
    collect(name);report(name)
