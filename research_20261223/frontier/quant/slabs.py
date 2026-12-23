from held import get
from pathlib import Path
import json,csv,hashlib,sys,struct
idx=json.load(open('cache/q14.index.json'))['weight_map']
out=csv.writer(sys.stdout,lineterminator='\n');out.writerow('model,layer,tensor,shard,dtype,rows,cols,row0,offset,length,key,sha256'.split(','))
for l,r in [(4,1920),(4,3840),(20,1920),(35,1920)]:
 k=f'model.layers.{l}.mlp.down_proj.weight';f=idx[k]
 b=get('q14',f,f'q14.{f}.h',0,131072)
 n=8+struct.unpack('<Q',b[:8])[0]; d=json.loads(b[8:n])[k]
 rows,cols=d['shape'];assert d['dtype']=='BF16' and cols==17408 and rows==5120
 first=n+d['data_offsets'][0]+r*cols*2
 key=f'slab.q14.{l}.{r}.bf16';size=128*cols*2
 print(key,first,size,file=sys.stderr,flush=True)
 blob=get('q14',f,key,first,size)
 out.writerow(['q14',l,k,f,'BF16',128,cols,r,first,size,key,hashlib.sha256(blob).hexdigest()]);sys.stdout.flush()
