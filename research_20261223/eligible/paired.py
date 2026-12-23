"""Align the issued decisions by instruction to separate churn and net errors."""
from pathlib import Path
import csv,struct
D=Path(__file__).resolve().parent
S=D.parent/'scratch/eligible/later'
def rows(p):return csv.DictReader((D/(p+'.csv')).open())
def tape(n,m,h):
    import hashlib
    b=(S/(n+'_'+str(m)+'.bp')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==h
    return (x for x in struct.iter_unpack('<QQQ4I8B',b)if 2000000<=x[3]<3500000)
ref={(r['case'],int(r['mode'])):r for r in rows('later')}
ph={(r['case'],int(r['mode']),int(r['eighths'])):r for r in rows('phase')}
print('case,changed,fixed,harmed,first,last,phase8,baseline,compact,cycles_saved,blocks_saved,delta_llc,delta_rows,delta_conflict')
for name in ['delta','charlie']:
    a,b=ref[name,1],ref[name,9];v=[]
    for x,y in zip(tape(name,1,a['bp_sha']),tape(name,9,b['bp_sha']),strict=True):
        assert x[:4]==y[:4]and x[7]==y[7]and x[9]==y[9]
        if x[8]!=y[8]:v.append((x[3],int(y[8]==y[7])))
    fixed=sum(k for _,k in v);harm=len(v)-fixed
    assert fixed-harm==int(a['hit_err'])-int(b['hit_err'])
    for p in [0,2,4,6]:
        h,t=ph[name,1,p],ph[name,9,p]
        for chk,e in [(h,a),(t,b)]:
            assert not int(chk['tail'])and chk['miss']==e['miss']
            if not p:assert chk['roi_sha']==e['roi_sha']and chk['hit_sha']==e['block_sha']
        print(name,len(v),fixed,harm,v[0][0],v[-1][0],p,h['cycles'],t['cycles'],*(int(h[k])-int(t[k])for k in ['cycles','blocks','llc','rowhit','rowmiss']),sep=',')
