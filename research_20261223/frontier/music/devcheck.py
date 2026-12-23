from device import *
def coin(t):
 return ((int(t)>>9)+.5)*2**-23
def sample(cdf,u):return (cdf<=u[...,None]).sum(-1)
def geom(q,p,x,h,r):
 diff=(p-q)[order[h]]
 current=diff[xr:=np.where(order[h]==x)[0][0]]
 step=0;length=1
 while length<V:
  sibling=xr^length
  other=diff[sibling:sibling+length].sum()
  t=coin(r[step]);step+=1
  if length==V//2 or (other>0 and t*(-current)<other):
   xr=sibling
   while length>1:
    length//=2
    left=max(0,diff[xr:xr+length].sum())
    right=max(0,diff[xr+length:xr+2*length].sum())
    if coin(r[step])*(left+right)>=left:xr+=length
    step+=1
   return order[h,xr]
  current+=other
  xr&=~length;length*=2
 raise RuntimeError()
def host(a,old,new,tape,noise,mode,kind):
 n=min(4,a[3]-a[0]);x=a[16:].reshape(4,H)
 w=np.diff(old,axis=-1,prepend=0)
 v=np.diff(new,axis=-1,prepend=0)
 head=np.zeros_like(x);tree=np.zeros_like(x)
 for j in range(n):
  k=min(3,j+a[1]);q=w[k];p=v[j];u=tape[j]
  h=np.arange(H)
  rates=p[h,x[j]]/q[h,x[j]]
  y=x[j].copy()
  back=np.ones(H)
  for l in range(H):
   if rates[l]>=1:
    head[j,l]=x[j,l];continue
   c=np.maximum(0,p[l]-q[l]).cumsum()
   ticket=((int(u[l])<<32|int(u[l+8]))*int(c[-1]))>>64
   d=y[l]=geom(q[l],p[l],x[j,l],l,u[64+l*24:])if mode==3 else c.searchsorted(ticket,side='right')
   back[l]=q[l,d]/p[l,d]
   head[j,l]=x[j,l]if coin(u[16+l])<rates[l]else d
  def visit(i,start,n):
   if n==1:return back[start],1<<start
   b=start+n//2
   left=rates[start:b].prod();right=rates[b:start+n].prod()
   if left>=1:
    t,r=visit(i*2+1,b,n//2);return t/left,r
   if right>=1:
    t,l=visit(i*2,start,n//2);return t/right,l
   g,l=visit(i*2,start,n//2);f,r=visit(i*2+1,b,n//2)
   alpha=(1-left)*max(0,right-g)/(1-g)
   beta=(1-right)*max(0,left-f)/(1-f)
   z=coin(u[24+i])*(1-left*right)
   if z<alpha:return g/right,l
   if z<alpha+beta:return f/left,r
   return g*f,l|r
  mask=visit(1,0,H)[1]if coin(u[32])>=rates.prod()else 0
  tree[j]=np.where((mask>>h)&1,y,x[j])
  if mask and mode==2:
   for trial in range(32):
    g=u[64+trial*9:64+(trial+1)*9]
    draw=sample(new[j],g[:8]>>8)
    if coin(g[8])>(q[h,draw]/p[h,draw]).prod():
     tree[j]=draw;break
 chosen=tree if mode else head
 changes=(chosen[:n]!=x[:n]).sum(-1)
 first=int(np.where(changes)[0][0])if changes.any()else n
 take=min(n,first+1)
 b=a.copy();b[0]+=take;b[1]=min(3,take);b[2]+=1
 b[4]+=int(first<n);b[5]+=int(changes[first])if first<n else 0
 b[6]+=n-take;b[7]+=n;b[8]=take;b[9]=first
 fresh=b[16:].reshape(4,H);fresh[:]=0
 lim=min(4,a[3]-b[0])
 for j in range(lim):
  row=min(n-1,j+take)
  if j<n-take and kind<2:fresh[j]=(tree if kind else head)[row]
  elif kind==3:fresh[j]=(v[row].astype('f')*noise[b[0]+j]).argmax(-1)
  else:fresh[j]=sample(new[row],tape[j,40:48]>>8)
 inp=np.full_like(x,V);inp[0]=chosen[take-1]
 inp[1:1+min(lim,3)]=fresh[:min(lim,3)]
 return inp,b,head,tree
def checks(N=512):
 rng=np.random.default_rng(77219)
 cycles=0;count=np.zeros(4,'i8')
 out=csv.writer(sys.stdout);out.writerow(['kind','trials','rows','input_diff','state_diff','ind_diff','tree_diff'])
 for source in ['unscaled','sparse','tiny','same']:
  sub=np.zeros_like(count);valid=0
  for i in range(N//4):
   a=np.zeros(48,np.int32);a[3]=8;a[0]=min(i%8,7);a[1]=i%4
   x=a[16:].reshape(4,H);n=min(4,a[3]-a[0]);valid+=n
   s=rng.normal(size=(4,H,V));w=rng.normal(size=s.shape)
   def law(r):
    r-=r.max(-1,keepdims=True)
    if source=='sparse':r[r<np.partition(r,-7,axis=-1)[...,-7:-6]]=-np.inf
    c=np.exp(r).cumsum(-1);return np.rint(c/c[...,-1:]*TICKET).astype('i')
   old=law(s)
   new=law(.5*w+s[np.minimum(np.arange(4)+a[1],3)])
   if source=='same':new=old[np.minimum(np.arange(4)+a[1],3)]
   if source=='tiny':
    new=old[np.minimum(np.arange(4)+a[1],3)].copy()
    new[...,:-1]=np.maximum.accumulate(np.minimum(TICKET,np.maximum(0,new[...,:-1]+rng.integers(-5,6,size=new[...,:-1].shape))),axis=-1)
   x[:]=sample(old[np.minimum(np.arange(4)+a[1],3)],rng.integers(TICKET,size=x.shape))
   tape=rng.integers(1<<32,size=(4,64),dtype='u4')
   mode=(i//4)%4;kind=(i//3)%4
   if mode>=2:tape=np.concatenate([tape,rng.integers(1<<32,size=(4,288 if mode==2 else 192),dtype='u4')],axis=-1)
   noise=(1/rng.exponential(size=(8,H,V))).astype('f')if kind==3 else np.ones(1,'f')
   ref=host(a,old,new,tape,noise,mode,kind)
   got=wave(*map(mx.array,(a,old,new,tape,noise)),mode,kind)
   mx.eval(got)
   for j in range(4):
    diff=np.count_nonzero(np.asarray(got[j])!=ref[j])
    sub[j]+=diff
    if diff and sub[j]==diff:
     print(source,i,j,mode,kind,np.asarray(got[j]),ref[j],file=sys.stderr)
  out.writerow([source,N//4,valid,*sub]);sys.stdout.flush()
  count+=sub
 assert not count.any()
if __name__=='__main__':checks(int(sys.argv[1])if len(sys.argv)>1 else 512)
