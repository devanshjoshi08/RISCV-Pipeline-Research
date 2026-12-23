"""Directly exercise the empty tape and 1–3-step tails on the compiled model."""
from two import *
from hashlib import sha256
assert os.environ['MLX_ENABLE_TF32']=='0'
mx.set_cache_limit(180*1024**2)
tok=Tokenizer.from_file(str(work/'tokenizer.json'))
m=Denoiser(True)
for n in (64,128):
    a=case(tok,n,1,23004)
    (i,w,u,_),nevents,rest=a
    methods=('ar1','ar2','joined','serial','serial2','furthest')
    functions={s:create(m,n,s) for s in methods}
    allpos=nevents+rest
    for total in (0,1,2,3):
        inputs=((i,w,u,mx.array(total,dtype=mx.int32)),total,allpos-total)
        hashes={}
        for s in methods:
            outputs=[]
            for sync in (1,4):
                actual,k,_=run(m,functions[s],s,inputs,sync)
                assert (total+2)//2+1<=k<=total+1 if total else k==1
                outputs.append((k,sha256(actual.tobytes()).hexdigest()[:16]))
            assert outputs[0]==outputs[1]
            hashes[s]=outputs[0][1]
        assert len(set(hashes.values()))==1 if not total else hashes['joined']==hashes['serial2']
        print(n,total,hashes,flush=True)
