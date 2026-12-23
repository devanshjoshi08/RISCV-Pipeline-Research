from pathlib import Path
import subprocess,io,hashlib,zipfile,struct,sys
SOURCE='https://diffusion-policy.cs.columbia.edu/data/'
EXP=SOURCE+'experiments/low_dim/pusht/diffusion_policy_transformer/'
CHECK=EXP+'train_0/checkpoints/epoch%3D0850-test_mean_score%3D0.967.ckpt'
OBS=SOURCE+'training/pusht.zip'
def read(url,a,b):
 data=subprocess.check_output(['curl','--fail','--silent','--show-error','--location','--retry','2','--max-time','100','--range',f'{a}-{b-1}',url])
 if len(data)!=b-a:raise ValueError((len(data),b-a,a,b))
 return data
class Remote(io.RawIOBase):
 def __init__(self,url,n,tail=196608):
  self.url,self.n,self.offset=url,n,0
  self.tail=read(url,n-tail,n)
  self.prefix=b''
  self.block=(0,b'')
 def seek(self,offset,whence=0):
  self.offset=(0,self.offset,self.n)[whence]+offset
  return self.offset
 def tell(self):return self.offset
 def seekable(self):return True
 def read(self,size=-1):
  a=self.offset
  b=self.n if size<0 else min(self.n,a+size)
  if b<=a:return b''
  self.offset=b
  for start,data in [(self.n-len(self.tail),self.tail),(0,self.prefix),self.block]:
   if a>=start and b<=start+len(data):return data[a-start:b-start]
  return read(self.url,a,b)
 def cache(self,a,b):
  self.block=(a,read(self.url,a,b))
def openmodel():
 r=Remote(CHECK,143687633);r.prefix=read(CHECK,0,1048576)
 return r,zipfile.ZipFile(r)
def openobs():
 r=Remote(OBS,30988725)
 return r,zipfile.ZipFile(r)
if __name__=='__main__':
 for maker in [openmodel,openobs]:
  r,z=maker()
  infos=z.infolist()
  print(len(infos),r.url)
  for v in infos[:6]+infos[-5:]:print(v.filename,v.compress_type,v.header_offset,v.file_size)
  if maker==openobs:
   print('top non-image fields')
   for v in infos:
    if '/img/' not in v.filename and v.filename.endswith(('.zarray','/.zattrs','/.zgroup')):print(v.filename,v.header_offset,v.file_size)
