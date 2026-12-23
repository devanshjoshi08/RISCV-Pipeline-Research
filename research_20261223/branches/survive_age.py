from pathlib import Path
from survivorship import *
def gen():
 s=Path('survivorship.cc').read_text()
 for a,b in [
   ('v.x>v.f+k','v.x>max(v.older,v.f)+k'),('I now=e.f+k;','I now=max(e.older,e.f)+k;'),
   ('if(v.older<=v.f+k)','if(v.older<=v.f)'),('bool alone=e.older<=now;','bool alone=e.older<=e.f;')]:
   assert s.count(a)==1;s=s.replace(a,b)
 Path('temp/survive_age.cc').write_text(s)
 subprocess.run(['clang++','-O3','-std=c++20','temp/survive_age.cc','-o','temp/survive_age'],check=True)
def run(mode):
 with open('survive_age'+mode+'.csv','w')as f,open('survive_sites_age'+mode+'.csv','w')as g:
   f.write('trace,k,alone,model,n,m,opp,err,cap,omn,flips,gains,loss,net,save,charge,full,bits\n')
   g.write('trace,k,alone,pc,q,n,m,net,age\n')
   for name,path,d,e,b in cases(mode):
      assert hashlib.sha256(path.read_bytes()).hexdigest()==d
      r=subprocess.run(['temp/survive_age',path,name,str(int(mode!='pip'))],capture_output=True,text=True)
      if r.returncode:raise RuntimeError((name,r.stderr[-300:]))
      v=r.stdout.splitlines()[0].split(',')
      
      print(name,v[4],v[5],e,flush=True)
      f.write(r.stdout);g.write(r.stderr)

if __name__=='__main__':
 gen()
 for mode in ['pip','4']:
    run(mode);report('survive_age'+mode+'.csv')
