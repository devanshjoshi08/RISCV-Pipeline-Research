"""Compare all paired viability counts to the independent verifier."""
from pathlib import Path
import csv,itertools as it,hashlib
D=Path(__file__).resolve().parent
A=D.parent/'audit'
panels=[]
def read(p):return list(csv.DictReader(p.open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    with (D/'parity.csv').open('w')as out:
        print('tag,rows,compared,mismatched,maxdiff,path_count,path_sha,tree_sha,draft_sha',file=out)
        for w in [2,4]:
            for family,early in it.product(['smol','qwen'],['early','late']):
                label=family+'_'+early;tag=label+'_'+str(w);stem='reject_'+tag
                p=A/(stem+'_paths.csv')
                assert sha(D.parent/'scratch/envelope'/(tag+'.path'))==sha(p)
                old={(x['sid'],x['draw'],x['mode']):int(x['kept'])for x in read(A/(stem+'_more.csv'))}
                tab=read(D/(tag+'.csv'))
                assert len(tab)==1536
                diffs=[]
                for x in tab:
                    k=int(x['scope']);g=int(x['guard'])
                    a,b={0:('plain','cond'),1:(None,'context'),2:('richplain','rich')}[k]if g else (None,'rich_exact'if k==2 else None)
                    for key,ref in [('plain',a),('cond',b)]:
                        if ref:diffs.append(int(x[key])-old[x['sid'],x['draw'],ref])
                    r={k:int(v)for k,v in x.items()}
                    assert r['joint']>=r['needed']and r['joint']<=min(r['cond'],r['scalar'])and r['cond']<=r['plain']
                    panels.append(dict(r,w=w,panel=label))
                print(tag,len(tab),len(diffs),sum(v!=0 for v in diffs),max(map(abs,diffs)),len(read(p)),sha(p),sha(A/(stem+'.tree')),sha(A/(stem+'.draft')),sep=',',file=out)
        assert len(panels)==12288
    cols='needed plain cond scalar joint joint_active joint_dots extra_frontier retro stronger'.split()
    print('width,panel,scope,guard,n,'+','.join(cols)+',improved,padded16_cond,padded16_joint')
    for w in [2,4]:
        for name in ['qwen_early','qwen_late','smol_early','smol_late','all']:
            for n,g in it.product(range(3),range(2)):
                t=[r for r in panels if r['w']==w and (name=='all'or name==r['panel'])and r['scope']==n and r['guard']==g]
                print(w,name,n,g,len(t),*(sum(r[k]for r in t)for k in cols),sum(r['joint']<r['cond']for r in t),*(sum((r[k]+15)//16*16 for r in t)for k in ('cond','joint')),sep=',')
if __name__=='__main__':run()
