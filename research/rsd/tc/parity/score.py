"""Always compare to same-wiring raw as well as the frozen original code."""
from pathlib import Path
import csv,sys
here=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('checks required')
def load(mode,folder):
    with (folder/(mode+'.csv')).open() as f:
        return [r for r in csv.DictReader(f) if r.get('rotation','0')=='0']
write=csv.writer(sys.stdout,lineterminator='\n').writerow
write('case fold arm units errors vs_same_raw vs_original_arm vs_original_raw arm_better arm_tied arm_worse'.split())
for test,n in [('sweep',14400),('rv',26),('new',11),('x86',57)]:
    sweep=test=='sweep'
    folder=here.parent/('diagnostic' if sweep else 'rotation')
    fields=['raw','p2','p12','marker']
    fields+=['count','loop_raw','loop_p12'] if sweep else ['union12']
    ref=load(test,folder)
    for name,src in [('original',folder),('parity',here),('rewire',here/'rewire'),('wire6',here/'wire6'),('mix5',here/'mix5')]:
        data=load(test,src)
        assert len(ref)==len(data)==n
        keep=list(data[0])[:11 if sweep else 3]
        for a,b in zip(ref,data):
            assert all(a[k]==b[k] for k in keep)
        if sweep:
            for r in load('collision',src):
                h=int(r['key_hex'],16)
                value=(h^(h>>14)^(h>>28))&16383
                if name=='parity':value^=(((h>>22)&127).bit_count()%2)<<7
                if name not in ('original','parity'):
                    for i,j in [(0,2),(8,3),(9,4),(12,5),(13,6),(14,7)]:
                        if i==14 and name!='wire6':continue
                        if i==0 and name=='mix5':continue
                        if h>>i&1:value^=(1<<(i%14))^(1<<j)
                    if name=='mix5' and h>>28&1:value^=128
                assert value==int(r['fold_hex'],16)
        def counts(rows,k):
            return [int(r[('errors_' if sweep else '')+k]) for r in rows]
        for arm in fields:
            test_counts=counts(data,arm)
            deltas=[x-y for x,y in zip(test_counts,counts(ref,arm))]
            total=sum(test_counts)
            write([test,name,arm,n,total,total-sum(counts(data,'raw')),sum(deltas),
                   total-sum(counts(ref,'raw')),sum(v<0 for v in deltas),deltas.count(0),sum(v>0 for v in deltas)])
