import numpy as np,sys
from data import data,probs,score
def evaluate(tag):
    a,x,w,g=data(tag);n,h,v=a['old'].shape;k=0 if tag.endswith('-a')else 50
    cutoff=12 if tag.startswith('music')else 7
    tr=a['lane']<cutoff;te=~tr
    X=x[np.arange(h),a['y']]-x[np.arange(h),a['x']]
    total=X.sum(1)
    delta=a['actual']-a['old']
    delta-=delta.mean(-1,keepdims=True)
    base=a['old'][te];p=probs(a['actual'][te],k)
    print(tag,len(a),tr.sum(),te.sum(),int(te.sum()/len(set(a['lane'][te]))),'test rows/lane',flush=True)
    def test(label,s,kq=k):
        r=score(p,probs(s,kq))
        print(label,*['%.5f'%np.mean(r[i])for i in ['bc','joint','heads','kl']],flush=True)
    test('stale',base)
    test('temp1.15',base/1.15)
    test('temp.95',base/.95)
    if k:
        test('expand64',base,64)
        test('expand90',base,90)
    # Fit scale of aligned output vector using only training histories.
    def shrink(label,raw):
        raw-=raw.mean(-1,keepdims=True)
        numer=(delta[tr]*raw[tr]).sum((0,2))
        scale=numer/(1e-9+(raw[tr]**2).sum((0,2)))
        test(label,base+scale[None,:,None]*raw[te])
    shrink('residual',((total*g)@w.reshape(-1,1024).T).reshape(n,h,v))
    shrink('embed',(total@x.reshape(-1,1024).T).reshape(n,h,v))
    # Simple readout on the difference of the unmodified input vectors.
    def learn(label,feature,ridge,norm=True):
        trX=feature[tr].astype(float);teX=feature[te].astype(float)
        if norm:
            avg=np.mean((trX*trX).sum(-1))
            trX/=np.sqrt(avg);teX/=np.sqrt(avg)
        gram=trX@trX.T
        reg=np.linalg.solve(gram+ridge*np.eye(len(trX)),trX@teX.T).T.astype(np.float32)
        pred=(reg@delta[tr].reshape(len(trX),-1)).reshape(-1,h,v)
        test(label,base+pred)
        if label=='linear':
            test('shuffled',base+np.roll(pred,53,axis=0))
            test('half',base+pred*.5)
            test('double',base+pred*2)
            test('warm', (base+pred)/1.08)
            test('peak', (base+pred)*1.05)
    learn('linear',total,1)
    learn('weak',total,.15)
    learn('strong',total,5)
    learn('separate',X.reshape(n,-1),1)
    for rank in [16,64,128]:
        trX=total[tr]
        val,vec=np.linalg.eigh(trX@trX.T)
        basis=(trX.T@vec[:,-rank:])/np.sqrt(val[-rank:])
        learn('rank'+str(rank),total@basis,.75)
if __name__=='__main__':
    for name in sys.argv[1:]:evaluate(name)
