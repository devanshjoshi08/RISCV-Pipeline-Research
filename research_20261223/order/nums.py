from two import *
def compare(m,n,lane):
    a=case(Tokenizer.from_file(str(work/'tokenizer.json')),n,lane,971181)
    (ids,w,u,_),total,rest=a
    fc,dc,wc=create(m,n,'joined')
    fe,de,we=create(m,n,'joined',True)
    b=fc(ids,w,u);r=fe(ids,w,u)
    raw_e=lambda i,j:law(m.scores(m(i[None])[0,j]))
    raw=mx.compile(raw_e)
    print(n,'pre',np.sum(np.array(b[0])!=np.array(r[0])),np.sum(np.array(b[2])!=np.array(r[2])))
    for wave in range(min(total//2,8)):
        state,t,q=b
        at=t.item()
        z=wc(*b,w,u,a[0][3]);g=we(*b,w,u,a[0][3])
        gold=raw(state,w[at:at+2]);standard=raw_e(state,w[at:at+2])
        print(n,wave,'id',np.sum(np.array(z[0])!=np.array(g[0])),'q',np.sum(np.array(z[2])!=np.array(g[2])),'diff compiled',np.sum(np.asarray(gold)!=np.asarray(standard)),flush=True)
        b=z
m=Denoiser(True)
for v in (64,128):compare(m,v,1)
