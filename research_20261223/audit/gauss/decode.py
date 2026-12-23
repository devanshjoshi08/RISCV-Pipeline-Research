from slices import *
import ctypes,ctypes.util,json
lib=ctypes.CDLL(ctypes.util.find_library('zstd') or '/opt/homebrew/lib/libzstd.dylib')
lib.ZSTD_decompress.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t]
lib.ZSTD_decompress.restype=ctypes.c_size_t
def unpack(b):
 version,codec,flags,item,n,block,length=struct.unpack_from('<4BIII',b)
 assert version==2 and n==block and length==len(b) and n<1000000
 if flags&2:return b[16:],item
 assert flags&4 and item in (4,8)
 off,zsize=struct.unpack_from('<II',b,16)
 assert off==20 and zsize+24==len(b)
 decoded=ctypes.create_string_buffer(n)
 got=lib.ZSTD_decompress(decoded,n,b[24:],zsize)
 assert got==n,(got,n)
 return decoded.raw,item
def unshuffle(raw,item):
 if len(raw)%(8*item):return raw
 count=len(raw)//item
 b=bytearray(len(raw))
 for i in range(count):
  for col in range(item):
   b[i*item+col]=sum(((raw[(col*8+k)*(count//8)+i//8]>>(i%8))&1)<<k for k in range(8))
 return bytes(b)
if __name__=='__main__':
 r,z=openobs()
 for p in ['meta/episode_ends','data/keypoint','data/state']:
  path='pusht/pusht_cchi_v7_replay.zarr/'+p+'/'
  infos=[i for i in z.infolist() if i.filename.startswith(path) and i.file_size]
  start=min(i.header_offset for i in infos);end=max(i.header_offset+i.compress_size+180 for i in infos)
  print(p,start,end,len(infos))
  r.cache(start,end)
  print(json.loads(z.read(path+'.zarray'))['chunks'])
  datum=next(k.filename for k in infos if k.filename.startswith(path+'0'))
  raw,item=unpack(z.read(datum))
  fmt='<10'+('q' if item==8 else 'f')
  print('raw',struct.unpack_from(fmt,raw))
  print('unshuffle',struct.unpack_from(fmt,unshuffle(raw,item)))
