"""Check passivity, information equivalence, and architectural branch order."""
import csv,hashlib,itertools,re,sys,shutil,statistics,math,contextlib
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'audit'),str(here.parents[1]/'discovery')]
import verify,records
assert __debug__
refs,sets,streams=verify.references()
keys=verify.jobs(sets['new'],['ct30','ct38'])
def package(stage,src):
    folder=src/stage
    results=verify.read_csv(folder/'summary.csv')
    assert list(map(verify.key,results))==keys and len(list(folder.glob('*/sim.log')))==22
    records.make(here/(stage+'.tar.xz'),dict(zip(keys,results,strict=True)),folder)
    shutil.copyfile(folder/'summary.csv',here/(stage+'.csv'))
def scan(mode,log,base,p):
    h=hashlib.sha256()
    n=a=b=seen=miss_clash=active=hit=skipped=corrected=regressed=0
    raw_disagree=filtered_disagree=prev=filtered=0
    identity=hashlib.sha256()
    for m in re.finditer(rb'^PAIR (\d+) (\d+) (\d+) ([01]) ([01]) ([01]) ([01])$',log,re.M):
        pc,x,z,ok,u,v,y=map(int,m.groups())
        h.update(m[1]+b' '+m[7]+b'\n')
        identity.update(b'SITE '+m[1]+b' '+m[2]+b' '+m[5]+b' '+m[7]+b'\n')
        if mode=='30':
            r,code=x,z;rt,enc=u,v
        else:
            r,code=z,x;rt,enc=v,u
        assert 0<=code<1<<30 and 0<=r<1<<30
        pattern=((code&4095)*0x1001001)&0x3fffffff
        rich=((code^pattern)&0x203fffff)==0
        decode=pattern if rich else code
        assert (decode^r)&0x1fffffff==0,(p,n,r,code)
        raw_disagree+=bool((prev^r)&0x1fffffff)
        filtered_disagree+=bool((filtered^r)&0x1fffffff)
        prev=(prev*2+y)&0x1fffffff
        if ok or y:filtered=(filtered*2+y)&0x1fffffff
        n+=1;hit+=ok;skipped+=not ok and not y
        seen+=r!=code;active+=rich and code!=pattern
        a+=rt!=y;b+=enc!=y
        corrected+=rt!=y==enc;regressed+=enc!=y==rt
        miss_clash+=not ok and u!=v
    assert n==int(refs[p][1]['conditional']) and h.hexdigest()==streams[p],p
    assert not miss_clash and b-a==regressed-corrected
    if base is not None:assert identity.digest()==base,(p,mode)
    return [n,hit,skipped,raw_disagree,filtered_disagree,seen,active,a,b,corrected,regressed]
def inspect(stage):
    rows=verify.read_csv(here/(stage+'.csv'))
    assert list(map(verify.key,rows))==keys
    with verify.archive(here/(stage+'.tar.xz')) as load,verify.archive(here/'../run/rtlnew.tar.xz') as ref:
        for job,row in zip(keys,rows):
            group=load(job)
            original=ref(job)
            sitehash=None
            if stage=='shadow':
                verify.same(verify.parse(job,original,refs,True)[0],row,job)
                sitehash=hashlib.sha256(b''.join(s for s in original[-1].splitlines(True) if s.startswith(b'SITE '))).digest()
            counts=scan(row['mode'],group[-1],sitehash,row['program'])
            assert counts[7 if row['mode']=='30' else 8]==int(row['direction_miss'])
            calls=['']*4
            if stage=='targets':
                calls=list(map(int,re.search(rb'^BTB_TC (\d+) (\d+) (\d+) (\d+)$',group[-1],re.M).groups()))
                req,taken,writes,overflow=calls
                assert req>=taken and req>=writes and not overflow
            group[-1]=re.sub(rb'^(?:BTB_TC|PAIR) [0-9 ]+\n',b'',group[-1],flags=re.M)
            verify.same(verify.parse(job,group,refs,False)[0],row,job)
            writer.writerow([stage,row['program'],row['mode'],row['cycles'],*counts,*calls])
if __name__=='__main__':
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow('stage program leader cycles retired conditional_hits unmarked_fallthroughs disagree29 filtered_disagree29 changed active raw_errors p12_errors corrected regressed btb_requests btb_taken btb_writes overflow'.split())
    for stage in ['shadow','targets']:
        if len(sys.argv)>1:package(stage,Path(sys.argv[1]))
        inspect(stage)
