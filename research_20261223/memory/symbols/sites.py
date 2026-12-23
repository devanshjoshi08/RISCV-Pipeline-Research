from pathlib import Path
import os,subprocess,sys
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here))
from run import traces
src=(here/'.build/symbol.cpp').read_text()
insert='''if(n>skip&&choice==PATH_ORACLE&&getenv("DUMP")){
                cerr<<n<<","<<a.pc<<","<<raw->pc<<","<<n-raw->seq<<","<<dist<<","<<p.dist<<","<<p.smb()<<","<<smb_ok<<","<<a.scalar()<<","<<ld.gpr<<","<<st.gpr<<","<<a.addr_inputs()<<","<<raw->single<<","<<int(a.src[0])<<","<<raw->reg<<","<<int(a.size)<<","<<raw->size<<","<<done-early<<","<<a.ea<<","<<n-raw->seq<<","<<a.value[a.first()]<<","<<ld.match(st,3)<<"\\n";
             }
             if(choice==PERFECT&&getenv("SITE")){
                auto pc=strtoull(getenv("SITE"),nullptr,0);
                match=(a.pc==pc)||smb_ok;
             }
             '''
key='if(match||path)out=min(done,early);'
assert src.count(key)==1;src=src.replace(key,insert+key)
out=here/'.build/symbol_sites.cpp';out.write_text(src)
subprocess.run([os.environ.get('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra','-Wpedantic','-I'+str(here),out,'-lz','-o',out.with_suffix('')],check=True)
inp=next(e for e in traces(['fresh']) if e.startswith('fresh_int='))
base=[out.with_suffix(''),'200000','1200000','5']
import csv,collections,io
r=subprocess.run([*base,'66',inp],capture_output=True,check=True,env={**os.environ,'DUMP':'1'},text=True)
c=list(csv.DictReader(io.StringIO(r.stdout)))
print('path',c[0]['cycles'],'all',c[1]['cycles'])
rows=[list(map(int,line.split(','))) for line in r.stderr.splitlines()]
hist=collections.Counter()
for x in rows:
 if not x[7]:hist[x[1]]+=x[17]
for pc,_ in hist.most_common(8):
 z=[x for x in rows if x[1]==pc and not x[7]]
 rr=subprocess.run([*base,'64',inp],capture_output=True,check=True,env={**os.environ,'SITE':str(pc)},text=True)
 cyc=int(next(csv.DictReader(io.StringIO(rr.stdout)))['cycles'])
 print('site',hex(pc),len(z),'opportunities',sum(x[17]for x in z),'single_site',int(c[0]['cycles'])-cyc,'top',[(j,collections.Counter(v[j] for v in z).most_common(2))for j in [2,4,5,8,10,11,12,15,21]])
