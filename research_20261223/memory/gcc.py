"""Independent causal register-source walk of GCC matched-branch observations."""
from pathlib import Path
import struct,hashlib,collections,json,compression.zstd as z
trace=(Path(__file__).resolve().parent/'../scratch/traces/spec26/721.gcc_r.sp1.0-16.zstprefix').read_bytes()
assert hashlib.sha256(trace).hexdigest()=='fd34e92cd87d766b93c5783832310245c3f8baf94226999523e246bbca5252ae'
tests=[(0x611177e09ee5,0x611177e0a116,650466,1026267,2327),(0x611177e0356a,0x611177e0101a,1256508,1631140,5293)]
g=z.ZstdDecompressor()
paths={pc:[] for case in tests for pc in case[:2]}
m=struct.Struct('<Q8B3Q')
n=0
regs=[None]*256
nearest=None
for i in range(0,len(trace),65536):
 t=g.decompress(trace[i:i+65536]); assert not len(t)%512
 for p in range(0,len(t),512):
   pc,br,taken,d1,d2,s1,s2,s3,s4,sto,_,ld=m.unpack_from(t,p)
   src=tuple(r for r in [s1,s2,s3,s4] if r and r!=26)
   if pc in paths: paths[pc].append((n,taken,regs[25],nearest))
   # Stop at loads, do not conflate load address with load contents.
   # Keep all input candidates when there are multiple dynamic paths.
   if ld:
      size=t[p+112]; nearest=(n,pc,ld,int.from_bytes(t[p+128:p+128+size],'little'))
      r=(nearest,)
   elif d1 or d2:
      r=tuple(sorted({q for s in src if regs[s] for q in regs[s]},reverse=True)[:6])
   if d1: regs[d1]=r
   if d2: regs[d2]=r
   n+=1
 if n>1800000:break
def summary(events):
 counts=lambda vals:[(hex(pc),ct) for pc,ct in collections.Counter(vals).most_common(8)]
 return dict(begin=events[0][0],end=events[-1][0],taken=sum(x[1] for x in events),
         cardinality=collections.Counter(len(x[2]) for x in events),
         dominant_load_pc=counts(x[2][0][1] for x in events if x[2]),nearest_load=counts(x[3][1] for x in events),
         lead_mode=collections.Counter(x[0]-x[2][0][0] for x in events if x[2]).most_common(5),
         unique_address=len({x[2][0][2] for x in events if x[2]}),unique_value=len({x[2][0][3] for x in events if x[2]}),
         examples=[(x[0],x[1],hex(x[2][0][2]),hex(x[2][0][3])) for x in events[:4] if x[2]])
out=[]
for a,b,start,end,length in tests:
 X=[x for x in paths[a] if x[0]>=start][:length];Y=[y for y in paths[b] if y[0]>=end][:length]
 assert len(X)==len(Y)==length
 both=[(x[2][0],y[2][0]) for x,y in zip(X,Y) if x[2] and y[2]]
 out.append(dict(sources=[hex(a),hex(b)],A=summary(X),B=summary(Y),
      equal_outcomes=sum(x[1]==y[1] for x,y in zip(X,Y)),paired=len(both),
      equal_addresses=sum(x[2]==y[2] for x,y in both),equal_values=sum(x[3]==y[3] for x,y in both),
      equal_both=sum(x[2:]==y[2:] for x,y in both),common_offsets=collections.Counter(y[2]-x[2] for x,y in both).most_common(6)))
print(json.dumps(out,indent=2))
