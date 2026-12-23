"""Select real nonempty lines from maintained in-lane C++ probes. Distinct lines."""
from pathlib import Path
import hashlib,random,statistics
files='ng.cc macro.h branch_io.h emission.hh rank_branch.hh rank_carry.hh rhythm.cc clocks.cc witness.cc phase.cc scope.hh residue_taps.hh'.split()
lines=set()
for name in files:
 data=Path(name).read_bytes()
 print(name,hashlib.sha256(data).hexdigest())
 for row in data.splitlines():
   if row.strip()and len(row)<128:lines.add(row)
lines=sorted(lines)
print('eligible',len(lines))
rng=random.Random(1715651)
with open('m5response.corpus','wb')as f:
 for lo,hi in [(0,127),(1,22),(23,48),(49,127)]:
   data=[r for r in lines if lo<=len(r)<=hi];rng.shuffle(data)
   take=512 if not lo else 128
   if len(data)<take:raise RuntimeError((lo,len(data)))
   data=data[:take]
   print('length',lo,hi,len(data),statistics.mean(map(len,data)),statistics.median(map(len,data)))
   for q in data:f.write(q+b'\n')

