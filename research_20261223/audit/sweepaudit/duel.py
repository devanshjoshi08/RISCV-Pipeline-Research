from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,os
s=Path('../../frontier/music/decoder.hh').read_text().replace('#pragma once','')
s=s[:s.index("static Vec project(")]+Path("duel.hh").read_text()+s[s.index("struct Layer {"):]
m=Path('../../sweeps/model.hh').read_text().replace('#pragma once','').replace('#include "../frontier/music/decoder.hh"',s)
c=Path("cost.cc").read_text().replace('#include "../../sweeps/model.hh"',m)
def sub(a,b):
 global c
 assert c.count(a)==1,a
 c=c.replace(a,b)
sub('Model net;',r'''
 Model net;
 auto prep=[](Vec&w,int width){
   Vec tmp(w.size());
   int d=w.size()/width;assert(width%32==0&&d%64==0);
   vector<__fp16> hw(w.size());
   for(int y=0;y<d;y+=32)for(int x=0;x<width;x+=32)
   for(int j=y;j<y+32;j++)for(int i=x;i<x+32;i++){
     float orig=w[j*width+i];tmp[i*d+j]=orig;
     __fp16 half=orig;assert(float(half)==orig);
     hw[(j/16)*16*width+i*16+j%16]=half;
   }
   w.swap(tmp);compressed.emplace(w.data(),std::move(hw));
 };
 prep(net.ends.heads,D);
 for(auto &l:net.layers){for(auto u:{&l.wq,&l.wk,&l.wv,&l.wo,&l.w1})prep(*u,D);prep(l.w2,F);}
''')
sub('for(int b:{1,4,12})','for(int b:{1,4})')
sub('net.reset(b);','net.reset(b);narrow=false;')
sub('array<int,4> test{1,2,4,6}','array<int,8> test{1,2,4,6,-1,-2,-4,-6}')
sub('idx<4','idx<8')
sub('int w=test[idx];','int w=abs(test[idx]);narrow=test[idx]<0;')
sub('seed,batch,base','narrow,seed,batch,base')
sub('cout<<seed<<','cout<<narrow<<","<<seed<<')
with TemporaryDirectory(dir='.') as td:
 exe=(Path(td)/'duel').resolve()
 subprocess.run(['c++','-std=c++20','-O3','-ffp-contract=off','-I'+str(Path('../../sweeps').resolve()),'-framework','Accelerate','-x','c++','-','-o',str(exe)],input=c,text=True,check=True)
 subprocess.run([exe,'720319','4'],cwd='../../frontier/music',env=dict(os.environ,VECLIB_MAXIMUM_THREADS='1'),check=True)
