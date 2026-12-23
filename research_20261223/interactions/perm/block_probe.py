"""TLC-like block exposure. Full state length 256, prefix 128, one 32-token block."""
from measure import cases,MDLM,bos,mask,torch,np,Path
from race import Tokenizer,home
def texts():
    rows=Path('prose.txt').read_text().splitlines()+[x+' '+y for x,y in zip(Path('extras.txt').read_text().splitlines(),Path('endings.txt').read_text().splitlines())]
    rows[-1]+=' The final comparison checks every transmitted sample against the expected sequence, including the first write after a reset.'
    return rows
def draw(p,s,n,rng):
    m=p.shape[0]
    y=np.zeros((n,m),dtype='i');w=np.empty((n,m))
    for j in range(m):
        c=np.cumsum(s[j],dtype='d')
        y[:,j]=np.searchsorted(c,rng.random(n)*c[-1])
        w[:,j]=p[j,y[:,j]]
    return y,w
def panel():
    model=MDLM();tok=Tokenizer.from_file(str(home/'tokenizer.json'))
    states={}
    for lane,txt in enumerate(texts()):
        prefix=[bos]+tok.encode(txt,add_special_tokens=False).ids[:127]
        assert len(prefix)==128
        rng=np.random.default_rng(99821+lane*127)
        for K in (1,2,4):
            x=torch.tensor([prefix+[mask]*128])
            for m in range(32,0,-K):
                ix=np.flatnonzero(x[0,:160].numpy()==mask);assert m==len(ix)
                z=model.head(model.hidden(x)[0,ix])[:,:mask]
                p=z.softmax(-1).numpy();q=(z/.8).softmax(-1).numpy()
                y,w=draw(p,q,32,rng)
                assert (w>0).all()
                take=np.argsort(rng.exponential(size=m)/w[0])[:K]
                for k in take:x[0,int(ix[k])]=int(y[0,k])
                states[f'l{lane}k{K}m{m}']=w
            print(lane,K,states[f'l{lane}k{K}m32'].mean(),states[f'l{lane}k{K}m16'].mean(),flush=True)
    np.savez('law/block.npz',**states)
if __name__=='__main__':panel()
