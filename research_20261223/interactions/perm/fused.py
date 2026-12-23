"""Two-stage tiled integer samplers for the frozen folded model LP."""
from pathlib import Path
here=Path(__file__).resolve().parent
import os,sys
sys.path.insert(0,str(here.parents[1]/'order'))
import mlx.core as mx
def setup(name,ins,out):
    return mx.fast.metal_kernel(name='direct_'+name,input_names=ins.split(),output_names=[out],
        source=(here/(name+'.metal')).read_text(),compile_options={'math_mode':'safe'})
reduce_tiles=setup('tile','z','meta')
sample_tiles=setup('tile2','z meta u','mark')
def fused(h,model,tickets):
    z=mx.addmm(model.bias,h,model.head.T)
    R=z.shape[0]
    parts=reduce_tiles(inputs=[z],grid=(R*99*32,1,1),threadgroup=(128,1,1),
       output_shapes=[(R,99,3)],output_dtypes=[mx.float32])[0]
    return sample_tiles(inputs=[z,parts,tickets],grid=(R*32,1,1),threadgroup=(32,1,1),
       output_shapes=[(R,2)],output_dtypes=[mx.int32])[0]
src=(here/'guard.py').read_text().split("exec(compile")[0]
exec(src)
patch(s[s.index('        z=model.scores(h[d])'):s.index('        clock=priority')],'''        choices=fused(h[d],model,tickets[d])
        v,weight=choices[:,0],choices[:,1]
''')
patch('u=rng.integers(TOTAL,size=(T-n,T)', 'u=rng.integers(TOTAL,size=(T-n,T,2)')
patch("for T in [64,128]:","for T in [int(x) for x in sys.argv[4].split(',')]:")
patch("arms=[('dense',32),('sparse',1),('guard16',1),('guard32',1),('guard32',3)]","arms=[('dense',32),('guard16',1),('guard32',1)]")
patch("+(ROOT/'extras.txt').read_text().splitlines()", "+[a+' '+b for a,b in zip((ROOT/'extras.txt').read_text().splitlines(),(ROOT/'endings.txt').read_text().splitlines())]")
exec(compile(s,__file__, 'exec'))
