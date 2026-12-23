"""Compile a separate model with offline-transposed weights and no-transpose projection."""
import pathlib,subprocess,tempfile,os,sys
P=pathlib.Path
decoder=P('../../frontier/music/decoder.hh').read_text().replace('#pragma once','')
model=P('../../sweeps/model.hh').read_text().replace('#pragma once','')
cost=P('cost.cc').read_text()
def patch(src,old,new):
 assert src.count(old)==1
 return src.replace(old,new)
decoder=patch(decoder,'CblasTrans,n,d,width,1,x.data(),width,w.data(),width,0','CblasNoTrans,n,d,width,1,x.data(),width,w.data(),d,0')
model=patch(model,'#include "../frontier/music/decoder.hh"',decoder)
cost=patch(cost,'#include "../../sweeps/model.hh"',model)
cost=patch(cost,'Model net;',r'''
 Model net;
 auto prep=[](Vec&w,int width){
  int d=w.size()/width;Vec tmp(w.size());
  assert(width%32==0 && d%32==0);
  for(int y=0;y<d;y+=32)for(int x=0;x<width;x+=32)
   for(int j=y;j<y+32;j++)for(int i=x;i<x+32;i++)tmp[i*d+j]=w[j*width+i];
  w.swap(tmp);
 };
 prep(net.ends.heads,D);
 for(auto&layer:net.layers){
  for(auto v:{&layer.wq,&layer.wk,&layer.wv,&layer.wo,&layer.w1})prep(*v,D);
  prep(layer.w2,F);
 }
''')
with tempfile.TemporaryDirectory(dir='.') as td:
 exe=(P(td)/'transposed').resolve()
 subprocess.run(['c++','-std=c++20','-O3','-ffp-contract=off','-I'+str(P('../../sweeps').resolve()),'-framework','Accelerate','-x','c++','-','-o',str(exe)],input=cost,text=True,check=True)
 subprocess.run([exe]+sys.argv[1:],cwd='../../frontier/music',env=dict(os.environ,VECLIB_MAXIMUM_THREADS='1'),check=True)
