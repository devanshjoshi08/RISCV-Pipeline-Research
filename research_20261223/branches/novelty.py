from survivorship import cases
from pathlib import Path
import subprocess,csv,hashlib
from collections import defaultdict,Counter
def run(mode='4'):
 subprocess.run(['clang++','-O3','-std=c++20','novelty.cc','-o','temp/novelty'],check=True)
 refs={v['case']:v for v in csv.DictReader(open('../eligible/later.csv')) if v['mode']==mode}
 with open('novelty_'+mode+'.csv','w')as f,open('novelty_'+mode+'_sites.csv','w')as g:
   f.write('case,k,d,h,n,e,good,bad,net,save,loss\n');g.write('case,k,pc,q,h,n,e,good,bad,net,save,loss\n')
   f.flush();g.flush()
   for name,path,d,e,b in cases(mode):
      inp=Path('../scratch/eligible/gtrace_last_'+name+'_3508192.trace')
      assert hashlib.sha256(path.read_bytes()).hexdigest()==d
      with inp.open('rb')as a:assert hashlib.file_digest(a,'sha256').hexdigest()==refs[name]['trace_sha']
      subprocess.run(['temp/novelty',inp,path,name],stdout=f,stderr=g,check=True)
      f.flush();g.flush();print(name,flush=True)
def report(mode='4'):
 d=defaultdict(Counter)
 for v in csv.DictReader(open('novelty_'+mode+'.csv')):
    k,a,h=[int(v[h])for h in 'kdh']
    for z in range(2):
       if z and v['case']=='whiskey':continue
       d[k,a,z,h].update({t:int(r)for t,r in v.items()if t!='case'})
 for (k,a,z,h),t in sorted(d.items()):
    if h:continue
    print(k,a,z,t['n'],t['e'],*[d[k,a,z,i]['net']for i in range(13)])
if __name__=='__main__':run();report()
