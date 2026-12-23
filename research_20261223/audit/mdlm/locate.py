from packed import *
def diagnose(m,tok,n):
    (_,first,_)=build(m,n)
    (x,w,u,e),_=make(tok,n,[8,9])
    batch=mx.arange(2,dtype=mx.int32)
    grid=mx.arange(n,dtype=mx.int32)
    ids,t,q=first(x,mx.zeros((2,),dtype=mx.int32),w,u,e)
    i,j,k=w[batch,t],w[batch,t+1],w[batch,t+2]
    xx=locate(q,u[batch,t,None])
    trial=mx.where(grid==i[:,None],xx[:,None],ids)
    h=m(mx.concatenate([ids,trial]))
    z=mx.concatenate([h[batch,i],h[batch+2,j],h[batch+2,k],h[batch,j]])
    @mx.compile
    def projections(z):
        y=m.scores(z)
        p=mx.softmax(y.astype(mx.float32),axis=-1,precise=True)
        w=(p*(1<<30)).astype(mx.int32)
        b=mx.cumsum(w,axis=-1)
        c=law(y)
        return y,p,w,b,c
    @mx.compile
    def compare_y(y):
        p=mx.softmax(y.astype(mx.float32),axis=-1,precise=True)
        w=(p*(1<<30)).astype(mx.int32)
        b=mx.cumsum(w,axis=-1)
        c=law(y)
        return p,w,b,c
    for f,d in [(projections,z),(compare_y,m.scores(z))]:
        a=f(d);b=f(d[:4]);c=f(d[4:])
        for k,(r,s,t)in enumerate(zip(a,b,c)):
            h=np.abs(np.array(r).astype(float)-np.array(mx.concatenate([s,t])).astype(float))
            print(n,f==projections,k,np.sum(h!=0),h.max())
m,tok=context()
for n in [64,128]:diagnose(m,tok,n)
