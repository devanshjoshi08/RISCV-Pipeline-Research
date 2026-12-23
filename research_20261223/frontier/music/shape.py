from metal import *
def main():
 m=Model()
 a=mx.array(inputs()[:40,0])
 base=prefill(m,a[:24]);cache=base.copy()
 r=mx.concatenate([m.call(a[24+i:25+i],24+i,cache)for i in range(9)])
 mx.eval(r);ref=np.asarray(r)
 for n in [1,2,3,5,9]:
  b=base.copy()
  got=m.call(a[24:24+n],24,b)
  mx.eval(got)
  d=np.abs(ref[:n]-np.asarray(got))
  print(n,'mean',d.mean((1,2)),'max',d.max(),'kv mismatch',np.mean(np.asarray(b[0][0])!=np.asarray(cache[0][0])[:,:,:24+n]),flush=True)
  x=m.embed(a[24:24+n],24)
  n1,n2,w=m.blocks[0]
  z=mx.fast.layer_norm(x,*n1,eps=1e-5)
  qkv=z@w[0].T
  y=mx.concatenate([m.embed(a[24+i:25+i],24+i)for i in range(n)])
  z1=mx.concatenate([mx.fast.layer_norm(y[i:i+1],*n1,eps=1e-5)for i in range(n)])
  qkv1=mx.concatenate([z1[i:i+1]@w[0].T for i in range(n)])
  print('input,norm,qkv',[(np.asarray(p)!=np.asarray(q)).mean()for p,q in [(x,y),(z,z1),(qkv,qkv1)]])
if __name__=='__main__':main()
