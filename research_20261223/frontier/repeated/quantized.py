import os,subprocess
from pathlib import Path
os.environ['VECLIB_MAXIMUM_THREADS']='1'
s=Path('work/coincidence.cc').read_text()
for a,b in [('#include "compare.hh"','#include "codes.hh"'),('F b=mul(a,m.read(pre+op,din*dout),n,din,dout);','F b=imul(l,a,m.read(pre+op,din*dout),n,din,dout,op);'),('int main(){','int main(int argc,char**argv){\n wbits=atoi(argv[1]);abits=atoi(argv[2]);'),(' return 0;\n}',Path('quality.inc').read_text()+' return 0;\n}')]:
 assert a in s;s=s.replace(a,b)
s=s[:s.index(' cout<<"dim,variant')]+s[s.index(' for(int l=0;l<NL;l++){x=tr.layer'):]
Path('work/codes.cc').write_text(s)
with open('quality.csv','w')as q:
 print('dim,W,A,N,match,cross_entropy,cosine',file=q,flush=True)
 for name,inc in [('smol','../select'),('qwen','../select/cache/qbuild')]:
  subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-I.','-I'+inc,'work/codes.cc','-framework','Accelerate','-o','work/codes'],check=True)
  with open(name+'_cost.csv','w')as f:
   print('dim,W,A,variant,layer,op,n,width,out,same,'+','.join(t+'_'+u for t in ('a','b','d')for u in ('nonzero','ones','digits','pairs','quads','octs','blocks')),file=f,flush=True)
   for w,a in [(0,0),(8,8),(8,4),(4,4)]:
    subprocess.run(['../repeated/work/codes',str(w),str(a)],stdout=f,stderr=q,cwd='../select',check=True)
