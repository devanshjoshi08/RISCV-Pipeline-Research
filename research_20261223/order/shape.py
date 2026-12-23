from tickets import *
import os
def test():
    print('MLX_ENABLE_TF32',os.environ.get('MLX_ENABLE_TF32'))
    for half in [True,False]:
        m=Denoiser(half)
        for n in [64,128,256]:
            ids=np.random.default_rng(n).integers(0,MASK,size=(2,n),dtype=np.int32)
            ids[0,20:]=MASK
            h=m(mx.array(ids[:1]));r=m(mx.array(ids))
            mx.eval(h,r)
            print('model',half,n,'body',np.sum(np.array(h[0])!=np.array(r[0])))
            # Project independently or with copies of a different state.
            gold=m.scores(h[0,:1]);g2=m.scores(h[0,:2])[:1]
            for w in [1,2,3,4,6,8,12,16,32,64]:
                y=m.scores(h[0,:w])
                alt=mx.concatenate([r[1,:w-1],h[0,:1]],axis=0)
                z=m.scores(alt)
                c=law(z)
                mx.eval(c)
                q=np.array(c)
                assert np.all(np.diff(q,axis=-1)>=0)and np.all(q[:,-1]==TOTAL)
                print(w,'cdf1',np.sum(q[-1]!=np.array(law(gold))[0]),'cdf2',np.sum(q[-1]!=np.array(law(g2))[0]),'reorder',np.sum(q[-1]!=np.array(law(y))[0]),'TV',.5*np.abs(np.diff(np.r_[0,q[-1]])/TOTAL-np.array(mx.softmax(z[-1],precise=True))).sum())
if __name__=='__main__':test()
