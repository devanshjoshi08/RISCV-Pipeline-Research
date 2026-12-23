"""Fixed real masked states and iid latent token confidence draws, no text output."""
from race import MDLM,Tokenizer,home,bos,mask,torch,np
from pathlib import Path
data={}
def cases():
    tok=Tokenizer.from_file(str(home/'tokenizer.json'))
    texts=Path('prose.txt').read_text().splitlines()+[x+' '+y for x,y in zip(Path('extras.txt').read_text().splitlines(),Path('endings.txt').read_text().splitlines())]
    texts[-1]+=' The final comparison checks every transmitted sample against the expected sequence, including the first write after a reset.'
    for lane,txt in enumerate(texts):
        ids=np.array([bos]+tok.encode(txt,add_special_tokens=False).ids[:127])
        assert len(ids)==128
        order=np.random.default_rng(73315+lane).permutation(np.arange(1,128))
        for m in (32,64,96,127):
            q=ids.copy();q[order[:m]]=mask
            yield lane,m,torch.tensor(q[None,:])
def main():
    model=MDLM();rng=np.random.default_rng(11679)
    for lane,m,x in cases():
        z=model.head(model.hidden(x)[0,x[0]==mask])[:,:mask]
        p=z.softmax(-1).numpy()
        r=(z/.8).softmax(-1).numpy()
        w=np.empty((64,m))
        for j in range(m):
            u=np.cumsum(r[j],dtype=float)
            w[:,j]=p[j,np.searchsorted(u,rng.random(64)*u[-1])]
        assert (w>0).all()
        data[f'case{lane}_{m}']=w
        print(lane,m,w.mean(),w.min(),w.max(),flush=True)
    np.savez('law/real.npz',**data)
if __name__=='__main__':main()
