from slices import *
from decode import unpack,unshuffle
import json,pickletools,math,array
assert sys.byteorder=='little'
CACHE=Path('cache');CACHE.mkdir(exist_ok=True)
def sha(x):return hashlib.sha256(x).hexdigest()
def tensors():
 r,z=openmodel()
 raw=z.read('archive/data.pkl');print('static-metadata',sha(raw))
 ops=list(pickletools.genops(raw))
 start=next(i for i,(o,a,p) in enumerate(ops) if o.name=='BINUNICODE' and a=='ema_model')
 finish=next(i for i,(o,a,p) in enumerate(ops) if i>start and o.name=='BINUNICODE' and a=='optimizer')
 out={}
 # Static inspection only. No unpickling and no calls to named objects.
 for n,(o,a,_) in enumerate(ops[start:finish],start):
  if o.name!='BINUNICODE' or not a.startswith(('model.','normalizer.params_dict.')) or '_dummy' in a:continue
  assert [o.name for o,a,p in ops[n+1:n+8]]==['LONG_BINPUT','LONG_BINGET','MARK','MARK','LONG_BINGET','LONG_BINGET','BINUNICODE']
  slot=ops[n+7][1];count=ops[n+10][1]
  assert slot.isdigit() and 177<=int(slot)<=349 and ops[n+6][1]==1263
  assert ops[n+13][0].name=='BINPERSID' and ops[n+14][1]==0
  j=n+15
  def tupleints(j):
   dims=[]
   while ops[j][0].name in ['BININT','BININT1','BININT2']:
    dims.append(ops[j][1]);j+=1
   assert ops[j][0].name=='TUPLE'+str(len(dims))
   return dims,j+2
  shape,j=tupleints(j);stride,j=tupleints(j)
  assert math.prod(shape)==count and len(shape)==len(stride)
  # PyTorch's square triangular mask may be noncontiguous after transposition.
  dense=[math.prod(shape[i+1:]) for i in range(len(shape))]
  assert all(dim==1 or d==s for dim,d,s in zip(shape,dense,stride)) or a=='model.mask',(a,shape,stride)
  assert a not in out;out[a]=(int(slot),shape,stride)
 assert len(out)==172,len(out)
 start=min(z.getinfo('archive/data/'+str(slot)).header_offset for slot,_,_ in out.values())
 last=max((z.getinfo('archive/data/'+str(slot)) for slot,_,_ in out.values()),key=lambda v:v.header_offset)
 end=last.header_offset+last.file_size+256
 r.cache(start,end)
 print('ema_bytes',start,end,sha(r.block[1]))
 names={}
 with open(CACHE/'ema.f32','wb') as f,open('tensors.tsv','w') as tab:
  for name,(slot,shape,stride) in out.items():
   b=z.read('archive/data/'+str(slot));count=math.prod(shape)
   assert len(b)==count*4
   if name in ('model.mask','model.memory_mask'):
    rows,cols=shape
    for i in range(rows):
     for j in range(cols):
      v=struct.unpack_from('<f',b,4*(stride[0]*i+stride[1]*j))[0]
      assert v==(0 if j<=i+int(name.endswith('memory_mask')) else -math.inf)
    continue
   if name.startswith('normalizer.'):names[name[23:]]=struct.unpack('<'+str(count)+'f',b)
   print(name,f.tell()//4,count,slot,','.join(map(str,shape)),sha(b),sep='\t',file=tab)
   f.write(b)
 print('ema_file',sha((CACHE/'ema.f32').read_bytes()));return names
def observations(names):
 r,z=openobs();data={}
 for p in ['meta/episode_ends','data/keypoint','data/state']:
  prefix='pusht/pusht_cchi_v7_replay.zarr/'+p+'/'
  info=[i for i in z.infolist() if i.filename.startswith(prefix) and i.file_size]
  start=min(i.header_offset for i in info);end=max(i.header_offset+i.compress_size+180 for i in info)
  r.cache(start,end)
  meta=json.loads(z.read(prefix+'.zarray'))
  print(p,start,end,sha(r.block[1]))
  shape=meta['shape'];dims=len(shape);chunk=meta['chunks']
  assert chunk[1:]==shape[1:]
  out=array.array('q' if meta['dtype']=='<i8' else 'f')
  for index in range(math.ceil(shape[0]/chunk[0])):
   name=prefix+str(index)+'.0'*(dims-1);blob=z.read(name)
   encoded,item=unpack(blob);decoded=unshuffle(encoded,item)
   assert len(decoded)==math.prod(chunk)*out.itemsize
   out.frombytes(decoded)
  data[p]=out[:math.prod(shape)]
 ends=data['meta/episode_ends'];assert len(ends)==206 and ends[-1]==25650 and all(x<y for x,y in zip(ends,ends[1:]))
 key=data['data/keypoint'];state=data['data/state']
 def observation(i):return key[18*i:18*i+18]+state[5*i:5*i+2]
 obs=[observation(i) for i in range(ends[-1])]
 assert len(obs[0])==20 and all(math.isfinite(x) for v in obs for x in v)
 for j,values in enumerate(zip(*obs)):
  mi,ma=min(values),max(values)
  assert abs(mi-names['obs.input_stats.min'][j])<0.002 and abs(ma-names['obs.input_stats.max'][j])<0.002,(j,mi,ma)
  assert abs(sum(values)/len(values)-names['obs.input_stats.mean'][j])<.01
 # Spaced episodes and positions. These are borrowed demonstrations; no split guarantee.
 with open(CACHE/'obs.f32','wb') as f,open('contexts.csv','w') as tab:
  print('case,episode,frame,start,end',file=tab)
  for ix in range(32):
   ep=(17+47*ix)%206;start=ends[ep-1] if ep else 0;stop=ends[ep]
   pos=start+1+(stop-2-start)*((ix%5)+1)//6
   print(ix,ep,pos,start,stop,sep=',',file=tab)
   f.write((obs[pos-1]+obs[pos]).tobytes())
 print('obs_file',sha((CACHE/'obs.f32').read_bytes()))
if __name__=='__main__':
 observations(tensors())
