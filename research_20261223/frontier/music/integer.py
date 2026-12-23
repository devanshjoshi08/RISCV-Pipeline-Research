from device import *
from ranktest import case
prelude=Path('core.metal').read_text()+'\n#define TH thread\n#define TG threadgroup\n#define DEV device\n#define CLZ(n) metal::clz(n)\n'+Path('rank.inc').read_text()
ranker=mx.fast.metal_kernel(name='rankedDecode',input_names=['state','previous','target','tape'],output_names=['heads','ranks','coupled','status'],source=Path('integer.metal').read_text(),header=prelude)
step=shader('integer_update','state target chosen heads ranks status tape','inputs next')
def integer(state,previous,target,tape,mode=1):
 return ranker(inputs=[state,previous,target,tape],template=[('joint',int(mode!=0))],grid=(1024,1,1),threadgroup=(256,1,1),output_shapes=[(4,H)]*4,output_dtypes=[mx.int32,mx.int32,mx.int32,mx.uint32])
def advance(state,previous,target,tape,mode):
 heads,ranks,coupled,status=integer(state,previous,target,tape,mode)
 chosen=heads if mode==0 else coupled
 inp,nxt=step(inputs=[state,target,chosen,heads,ranks,status,tape],template=[('retain',int(mode!=2))],grid=(32,1,1),threadgroup=(32,1,1),output_shapes=[(4,H),(80+32*H,)],output_dtypes=[mx.int32,mx.int32])
 return inp,nxt,heads,ranks,coupled,status
def test(n):
 rng=np.random.default_rng(721927)
 total=splices=changes=steps=0
 for rep in range(n):
  cases=[case(rng,rep*4+j)for j in range(4)]
  a=np.zeros(80+32*H,np.int32);a[3]=8
  a[16:48]=np.stack([c[3]for c in cases]).ravel()
  a[48:80]=np.stack([c[4]for c in cases]).ravel()
  old=np.stack([c[0]for c in cases]);new=np.stack([c[1]for c in cases])
  deck=rng.integers(1<<32,size=(8,4,32),dtype='u4')
  deck[0,:,:8]=np.stack([c[5]for c in cases])
  result=advance(*map(mx.array,(a,old,new,deck)),1)
  mx.eval(result)
  x,b,heads,ranks,ys,stats=map(np.asarray,result)
  for i,c in enumerate(cases):
   v=sum(int(t)<<(32*j)for j,t in enumerate(stats[i,:7]))
   assert np.array_equal(ys[i],c[6])and v==c[7]and 0<int(stats[i,7])<=57,(rep,i,v,c[7],ys[i],c[6],stats[i,7])
   total+=1;splices+=c[9];changes+=c[8];steps=max(steps,int(stats[i,7]))
  assert not b[11]
  emitted=b[80:80+b[0]*H].reshape(-1,H)
  assert np.array_equal(emitted,ys[:b[0]])
 print('rows,changed_leaves,splices,max_ticks')
 print(total,changes,splices,steps,sep=',')
if __name__=='__main__':test(int(sys.argv[1])if len(sys.argv)>1 else 256)
