from two import *
import hashlib
def check():
    mx.set_cache_limit(180*1024**2)
    tok=Tokenizer.from_file(str(work/'tokenizer.json'))
    m=Denoiser(True)
    for n in [64,128]:
        for lane in [1,3]:
            a=case(tok,n,lane,971181)
            for s in ['joined','serial2']:
                val,c,t=run(m,create(m,n,s,True),s,a,1,True)
                b,k,elapsed=run(m,create(m,n,s),s,a,12,False)
                print(n,lane,s,c,k,hashlib.sha256(val.tobytes()).hexdigest(),np.sum(val!=b),flush=True)
                assert c==k and np.array_equal(val,b)
                if s=='joined':truth=val
                else:assert np.array_equal(val,truth)
if __name__=='__main__':check()
