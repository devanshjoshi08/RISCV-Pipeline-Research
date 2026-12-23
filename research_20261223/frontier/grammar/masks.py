"""Replay archived legal JSON examples and retain only masks and timing geometry."""
from fetch import *
import llguidance as ll
import numpy as np, tarfile, json, sys, gzip, csv
from collections import defaultdict
spec=dict(qwen=('q.tokenizer.json',151936,151645),smol=('tokenizer.json',49152,0))
groups=['BFCL','Github_easy','Github_hard','Snowplow']
def sample(per):
 fetch()
 picked=defaultdict(list)
 with tarfile.open(archive,'r|gz')as stream:
  for m in stream:
   if not m.isfile() or '/maskbench/data/'not in m.name or not m.name.endswith('.json'):continue
   stem=m.name.rsplit('/',1)[1]
   g=next((k for k in groups if stem.startswith(k)),None)
   if not g:continue
   if m.size>1200000:continue
   rank=hashlib.sha256(('grammar:1:'+stem).encode()).digest()
   buf=picked[g]
   if len(buf)==per and rank>=buf[-1][0]:continue
   buf.append((rank,stem,stream.extractfile(m).read()))
   buf.sort()
   if len(buf)>per:buf.pop()
 return [(group,stem,json.loads(raw))for group in groups for _,stem,raw in picked[group]]
def check(doc,tok,v):
 valid=[r for r in doc['tests']if r['valid']]
 if not valid:return 'novalid',[]
 text=json.dumps(valid[0]['data'],ensure_ascii=False,separators=(',',':'))
 ids=tok.tokenize_str(text)
 if tok.decode_bytes(ids)!=text.encode():return 'tokenizer',[]
 if len(ids)>1024:return 'long',[]
 try:
  grammar=ll.LLMatcher.grammar_from_json_schema(json.dumps(doc['schema']),overrides={'whitespace_flexible':True})
  m=ll.LLMatcher(tok,grammar,log_level=0)
 except Exception:return 'unsupported',[]
 if m.is_error():return 'unsupported',[]
 seq=[]
 for i in ids:
  z=m.compute_bitmask()
  assert len(z)==v//8,(len(z),v)
  if not(z[i//8]&(1<<(i%8))):return 'masked',[]
  seq.append((i,z))
  if not m.consume_token(i):return 'consume',[]
 if not m.is_accepting():return 'final',[]
 return 'ok',seq
def run(name,docs):
 path,v,eos=spec[name]
 tok=ll.LLTokenizer(str(Path('../select/cache')/path),n_vocab=v,eos_token=eos)
 assert tok.vocab_size==v
 unique={}
 def record(z):
  if z not in unique:unique[z]=len(unique)
  return unique[z]
 with open(f'{name}.csv','w')as f:
  out=csv.writer(f);out.writerow(['group','filename','status','length','id_hash','mask_ids'])
  for group,key,d in docs:
   status,seq=check(d,tok,v)
   out.writerow([group,key,status,len(seq),hashlib.sha256(np.array([i for i,_ in seq],np.int32).tobytes()).hexdigest(),' '.join(str(record(z))for _,z in seq)])
 with gzip.open(f'work/{name}.masks.gz','wb',compresslevel=2)as f:
  for z in unique:f.write(z)
 out=csv.writer(sys.stdout)
 out.writerow([name,'docs',len(docs),'unique',len(unique),'disk',Path(f'work/{name}.masks.gz').stat().st_size])
if __name__=='__main__':
 dataset=sample(int(sys.argv[1]))
 for model in sys.argv[2:]:run(model,dataset)
