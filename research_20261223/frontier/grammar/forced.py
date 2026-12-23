from simulate import *
class Job(Request):
 def visible(self,V):
  # Every future state used in scheduling requires a unique predecessor ID.
  j=self.idx
  while j<len(self.seq)and self.seq[j][1]==1:j+=1
  self.f=j-self.idx;self.d=int(j<len(self.seq));self.b=self.d and self.seq[j][2]>=V*.4
def replay(seqs,V,T,B,N,policy,guard=3):
 stream=iter(enumerate(seqs));t=0;ready=[];expire=False
 h=positions=waves=0;gaps=[];span=[]
 def refill():
  nonlocal expire
  while len(ready)<N:
   try:i,z=next(stream)
   except StopIteration:expire=True;break
   r=Job(i,z,t);r.visible(V);ready.append(r)
 refill()
 while ready:
  due=any(t-r.wait>=ceil(N/B)*guard for r in ready)
  if due or policy=='age':
   order=ready;mode='single'
  elif policy=='fwd':order=ready;mode='chunks'
  else:
   sparse=[r for r in ready if not r.b]
   broad=[r for r in ready if r.b]
   capacity=sum(r.f+r.d for r in sparse)+sum(r.f for r in broad)
   if capacity>=B and (len(broad)<B or not ready[0].b):
    order=sparse+broad;mode='cheap'
   else:order=sorted(broad,key=lambda r:r.f)+sparse;mode='costly'
  used=0;chosen=[]
  if mode=='chunks':
   for r in order:
    n=min(r.f+r.d,B-used)
    chosen.append((r,n));used+=n
    if used==B:break
  else:
   alloc={}
   for r in order:
    cap=r.f+int(r.d and not (mode=='cheap'and r.b))
    if cap and used<B:alloc[r]=1;used+=1
   for r in alloc:
    cap=r.f+int(r.d and not (mode=='cheap'and r.b))
    z=min(cap-1,B-used)
    alloc[r]+=z;used+=z
   chosen=list(alloc.items())
  assert used>0
  active=0
  for r,g in chosen:
   assert g<=r.f+r.d
   if g>r.f:active|=r.seq[r.idx+g-1][0]
  if not expire:
   waves+=1;positions+=used;h+=active.bit_count()
  t+=1
  paid={r for r,_ in chosen};ready=[r for r in ready if r not in paid]
  for r,g in sorted(chosen,key=lambda x:(x[0].wait,x[0].uid)):
   gaps.append(t-r.wait)
   r.idx+=g;r.wait=t
   if r.idx<len(r.seq):r.visible(V);ready.append(r)
   else:span.append((t-r.start)/r.idx)
  refill()
 return [positions,waves,h/(waves*V),(waves+h*T/V)*B/positions,np.quantile(gaps,.99),max(gaps),np.mean(span)]
def main():
 out=csv.writer(sys.stdout)
 out.writerow('model,scope,B,N,policy,seed,emitted,waves,tiles,weight,p99_gap,max_gap,flow'.split(','))
 for model in sys.argv[1:]:
  dataset,V,T=read(model)
  for scope,group in [('all',sum(dataset.values(),[])),('bfcl',dataset['BFCL'])]:
   seed=5147
   z=group.copy();random.Random(seed).shuffle(z)
   for B in (4,8,16):
    for N in (B,B+B//4,B+B//2):
     for policy in ('age','fwd','cluster'):
      out.writerow([model,scope,B,N,policy,seed,*replay(z,V,T,B,N,policy)]);sys.stdout.flush()
if __name__=='__main__':main()
