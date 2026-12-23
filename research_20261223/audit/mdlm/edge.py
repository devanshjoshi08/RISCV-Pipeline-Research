from packed import *
from pathlib import Path
import inspect
m,tok=context()
source=inspect.getsource(run)
print('sha256 two.run',sha256(source.encode()).hexdigest())
for n in [64,128]:
    (ids,w,u,_),k,r=case(tok,n,8,776529)
    methods=('ar2','joined','furthest','serial2')
    funcs={style:create(m,n,style)for style in methods}
    for total in [0,1]:
        tail=k+r-total
        tape=(ids,w,u,mx.array(total,dtype=mx.int32)),total,tail
        idx=np.array(w)[:total+tail]
        # Fill the exact stochastic singleton then one greedy terminal call.
        state=np.array(ids).copy()
        if total:
            i=idx[0]
            z=m(ids[None])[0]
            c=np.array(law(m.scores(mx.stack([z[i],z[i]]))[0]))
            state[i]=np.searchsorted(c,int(u[0].item()),side='right')
        seek=mx.array(idx[total:])
        logits=m.scores(m(mx.array(state)[None])[0,seek])
        state[idx[total:]]=np.argmax(np.array(logits),axis=-1)
        for style in methods:
            try:
                result,cnt,_=run(m,funcs[style],style,tape,8)
            except AssertionError:
                print(n,total,style,'assert')
                continue
            assert cnt==total+1 and np.array_equal(result,state)
            print(n,total,style,cnt,sha256(result.tobytes()).hexdigest())
