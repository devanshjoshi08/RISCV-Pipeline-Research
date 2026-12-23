import fused as f
from fused import mx,np
r=16
class Synthetic:
    bias=mx.zeros(50258,mx.float16)
    head=mx.array(np.random.default_rng(31).normal(size=(50258,8)).astype('f2'))
x=mx.ones((r,8),mx.float16)
u=mx.array(np.random.default_rng(43).integers(1<<24,size=(r,2),dtype=np.int32))
@mx.compile
def fn(x,u):return f.fused(x,Synthetic,u)
z=fn(x,u)
print(z)
assert np.min(np.array(z))>=0
