from pathlib import Path
import os,subprocess,sys
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here))
from run import traces
src=(here/'.build/symbol.cpp').read_text()
def patch(k,v):
 global src
 assert src.count(k)==1,k
 src=src.replace(k,v)
patch('Symbols *sym=nullptr;int choice=0;', '''Symbols *sym=nullptr;int choice=0;
    int actual[66]{},spec[66]{},target=0;
    static constexpr u64 site=0xfffff0d8f180ULL;''')
patch('int issue=dec+2,data=dec+1;', '''int issue=dec+2,data=dec+1;
       int g=0;for(int k=0;k<a.nin;k++)g=max(g,spec[a.src[k]]);''')
patch('if(match||path)out=min(done,early);','''if(choice==PERFECT&&getenv("SITE"))match=a.pc==site||smb_ok;
             if(match||path)out=min(done,early);
             if(out<done&&(!getenv("SITE")||a.pc==site&&!smb_ok))g=max(g,done);'''.replace('||a.pc==site&&!smb_ok','||(a.pc==site&&!smb_ok)'))
patch('} else if(a.branch() && brmiss && (setup&4))front=max(front,done+10);','''} else if(a.branch() && brmiss && (setup&4)){
          int redirect=done;
          for(int k=0;k<a.nin;k++){
              int name=a.src[k];
              if(actual[name]>reg[name])s.sym_unique+=actual[name]-reg[name];
              if(getenv("DIRECT"))redirect=max(redirect,actual[name]+1);
          }
          if(getenv("VALIDATE"))redirect=max(redirect,g+1);
          front=max(front,redirect+10);
       }''')
patch('ver[d]=n;','''ver[d]=n;
          spec[d]=(a.upd&&d==a.base)?0:g;
          actual[d]=reg[d];
          if(a.load()&&(!a.upd||d!=a.base)&&((!getenv("SITE"))||a.pc==site))actual[d]=done;''')
# Do not use the extra diagnostics in this generated program. Outputs for the table are cycles only.
out=here/'.build/guards.cpp';out.write_text(src)
subprocess.run([os.environ.get('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra','-Wpedantic','-I'+str(here),out,'-lz','-o',out.with_suffix('')],check=True)
inp=next(e for e in traces(['fresh']) if e.startswith('fresh_int='))
import csv,io
print('setup,site,verification,path,perfect,saved')
for setup in [5,7,1]:
 for target in [True,False]:
  for verify in ['OPEN','DIRECT','VALIDATE']:
   if setup==1 and verify!='OPEN':continue
   env=dict(os.environ);env[verify]='1'
   if target:env['SITE']='1'
   r=subprocess.run([out.with_suffix(''),'200000','1200000',str(setup),'66',inp],capture_output=True,check=True,env=env,text=True)
   c=list(csv.DictReader(io.StringIO(r.stdout)))
   v=[int(x['cycles']) for x in c]
   print(setup,int(target),verify,*v,v[0]-v[1],sep=',',flush=True)
