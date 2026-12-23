"""Independent 1-based SPEC26 caller reconstruction. Read only the stated prefix."""
import csv,struct,sys,hashlib,bisect,os
from array import array
from collections import Counter,defaultdict
from pathlib import Path
from compression import zstd
root=Path(__file__).resolve().parents[2]
case='710.omnetpp_r.sp2'
row=next(r for r in csv.DictReader((root/'inputs/spec26_prefix.csv').open())if r['name']==case)
file=root/'scratch/traces/spec26'/row['path']
assert hashlib.sha256(file.read_bytes()).hexdigest()==row['sha256']
N=1800000;warm=600000
A=0x75b4ad8bcc43
C=0x75b4ad8bccbf
B=0x75b4ad8b980e
L=0x75b4ad8bccc6
retpc=C+3
pcs,stores,loads,sdata,ldata=[array('Q',[0])for _ in range(5)]
types,rlen,slen=[bytearray([0])for _ in range(3)]
loc=defaultdict(list)
unpack=struct.Struct('<Q8xQ8xQ72xB3xB3xB7xQ248xQ120x')
assert unpack.size==512
with zstd.open(file,'rb')as f:
    for i in range(1,N+1,4096):
       block=f.read(min(N-i+1,4096)*512)
       assert len(block)==min(N-i+1,4096)*512
       for j,(pc,sa,la,nr,nw,kind,lv,sv) in enumerate(unpack.iter_unpack(block),i):
           pcs.append(pc);stores.append(sa);loads.append(la);rlen.append(nr);slen.append(nw)
           types.append(kind);ldata.append(lv);sdata.append(sv)
           if pc in (A,C,B,L,retpc):loc[pc].append(j)
assert len(pcs)==N+1
def overlap(addr,w,x):return w and (addr<x+8 and x<addr+w)
def before(lst,i):
    k=bisect.bisect_left(lst,i)
    return lst[k-1] if k else 0
def after(lst,i):
    k=bisect.bisect_right(lst,i)
    return lst[k] if k<len(lst)else 0
def frame(i):
    assert types[i]==4 and slen[i]==8 and sdata[i]==retpc
    for j in range(i+1,min(N+1,i+50000)):
       if types[j]==5 and rlen[j]==8 and loads[j]==stores[i] and ldata[j]==retpc:
          assert j==N or pcs[j+1]==retpc
          return j
    return 0
def candidates(path):
   rows=csv.DictReader(open(path))
   return {int(r['load']):(int(r['first']),int(r['second']))for r in rows if r['case']==case and int(r['pcA'],16)==A and int(r['pcB'],16)==B and int(r['pcL'],16)==L}
expected=candidates(sys.argv[1]);assert expected==candidates(sys.argv[2])
rows=[];visited=set();seenB=set();checked=set()
for c in loc[C]:
   a=before(loc[A],c);e=frame(c);b=after(loc[B],c);l=after(loc[L],e) if e else 0
   if not e or b>=e:b=0
   if not l or not e or l-e>12 or pcs[e+1]!=retpc:l=0
   if not a or c-a>300 or before(loc[C],c)>a:a=0
   if a:assert slen[a]==8
   if l:assert rlen[l]==8
   if b:assert slen[b]==8
   x=stores[a]if a else loads[l] if l else 0
   if l:visited.add(l)
   if b:seenB.add(b)
   storesInside=[k for k in range(c+1,e) if x and overlap(stores[k],slen[k],x)]
   between=[k for k in range(a+1,l)if overlap(loads[k],rlen[k],x)]if a and l else []
   same=int(l>0 and bool(x) and loads[l]==x)
   overwrite=int(b>0 and bool(x) and stores[b]==x)
   val=int(same and b and overwrite and sdata[b]==ldata[l])
   tight=int(l in expected)
   if tight:
      assert expected[l]==(a,b) and same and overwrite and val and not between and storesInside==[b]
      assert [k for k in range(a,l) if overlap(stores[k],slen[k],x)]==[a,b]
      checked.add(l)
   rows.append(dict(c=c,region=('warm' if c<=warm else 'measure'),a=a,b=b,e=e,l=l,callee=hex(pcs[c+1]),before=c-a if a else -1,inside=e-c if e else -1,
       after=l-e if l else -1,dest=hex(x),aZero=int(bool(a)and not sdata[a]),aSameL=same,bSame=overwrite,
       bMatches=val,anyOverlap=int(bool(storesInside)),priorReads=len(between),earlyCase=tight))
   if os.getenv('FIELDS'):
      assert l==e+2 and a and x and same and not between
      assert stores[c-2]==x-72 and sdata[c-2]==x
      assert loads[e+1]==x+16 and rlen[e+1]==4
      tag=ldata[e+1]&0xffffffff
      if pcs[c+1]==0x75b4ad8b97c0:
         assert loads[c+11]==x-72 and ldata[c+11]==x
         assert (e-c)==(28 if b else 26)
         assert stores[c+18]==(x if b else x+12)
         assert bool(b)==bool(storesInside)
         if b:assert stores[c+19]==x+8 and stores[c+20]==x+16 and tag==1
         else:assert tag==0 and not ldata[l]
         ident=int(bool(b))
      else:
         assert pcs[c+1]==0x75b4ad8bc050 and e-c==39
         assert loads[c+18]==x-72 and ldata[c+18]==x
         assert stores[c+21]==x and stores[c+22]==x+8 and stores[c+30]==x+16 and tag==6
         ident=2
      rows[-1].update(ident=ident,payload=ldata[l],tag=tag)
assert checked==set(expected)
writer=csv.DictWriter(sys.stdout,fieldnames=rows[0],lineterminator='\n');writer.writeheader();writer.writerows(rows)
for tag,lo,hi in [('warm',1,warm),('measure',warm+1,N),('all',1,N)]:
   z=[r for r in rows if lo<=r['c']<=hi]
   print(tag,'PC A C B L',*(sum(lo<=i<=hi for i in loc[p])for p in [A,C,B,L]),'count',len(z),file=sys.stderr)
   print('a b e l paired defaultZero bSame bMatches anyAliased noPrior candidate',
      *(sum(bool(r[k])for r in z)for k in 'a b e l aSameL aZero bSame bMatches anyOverlap'.split()),sum(not r['priorReads']for r in z),sum(r['earlyCase']for r in z),file=sys.stderr)
   print('callees',Counter(r['callee']for r in z).most_common(6),file=sys.stderr)
   print('unmapped loads stores',sum(i not in visited and lo<=i<=hi for i in loc[L]),sum(i not in seenB and lo<=i<=hi for i in loc[B]),file=sys.stderr)
