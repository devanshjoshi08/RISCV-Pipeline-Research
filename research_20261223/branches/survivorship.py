from pathlib import Path
import csv,subprocess,hashlib,sys
from collections import Counter,defaultdict
def build():
 subprocess.run(['clang++','-O3','-std=c++20','survivorship.cc','-o','temp/survivorship'],check=True)
def cases(mode):
 if mode=='pip':
   for v in csv.DictReader(open('../audit/stream_hashes.csv')):
      name=v['trace'];yield name,Path('../audit/pip_streams')/('pip.'+name+'.policy2.bin'),v['sha256'],v['roi_errors'],v['roi_branches']
 else:
   for v in csv.DictReader(open('../eligible/later.csv')):
      if int(v['mode'])!=int(mode):continue
      name=v['case'];yield name,Path('../scratch/eligible/later')/(name+'_'+mode+'.bp'),v['bp_sha'],v['hit_clean'],None
def run(mode):
 with open('survive_'+mode+'.csv','w')as f,open('survive_sites_'+mode+'.csv','w')as g:
   f.write('trace,k,alone,model,n,m,opp,err,cap,omn,flips,gains,loss,net,save,charge,full,bits\n')
   g.write('trace,k,alone,pc,q,n,m,net,age\n')
   for name,path,d,e,b in cases(mode):
      assert hashlib.sha256(path.read_bytes()).hexdigest()==d
      r=subprocess.run(['temp/survivorship',path,name,str(int(mode!='pip'))],capture_output=True,text=True)
      if r.returncode:raise RuntimeError((name,r.stderr[-300:]))
      v=r.stdout.splitlines()[0].split(',')
      if b:assert v[4]==b and v[5]==e
      print(name,v[4],v[5],e,flush=True)
      f.write(r.stdout);g.write(r.stderr)
def report(path):
 r=defaultdict(Counter)
 for v in csv.DictReader(open(path)):
   r[int(v['k']),int(v['alone']),int(v['model'])].update({k:round(float(x)) for k,x in v.items() if k!='trace'})
 print('k n m err cap omn | net(all/live/alone/static4/live4/alone4) charge0 charge1 charge5 uncertainty_live(all → age)')
 for (k,b,h),z in sorted(r.items()):
   if h:continue
   a=[r[k,b,i]for i in range(6)]
   print(str(k)+('a'if b else ''),*[z[t]for t in ('n','m','err','cap','omn')],*[v['net']for v in a],*[v['save']-v['charge']for v in (a[0],a[1],a[5])],a[0]['bits']-a[1]['bits'])
if __name__=='__main__':
 for mode in sys.argv[1:] or ['pip']:
   if mode.endswith('.csv'):report(mode)
   else:build();run(mode);report('survive_'+mode+'.csv')
