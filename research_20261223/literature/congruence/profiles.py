"""Characterize leading represented site for each suspect class of witnesses."""
from onehot import *
import lzma,struct
def classify(t):
    if t in roots:return 64
    if t in low+high:return 8
    if t in word:return 16
    if t in dword:return 32
    assert False,t
def rows():
    groups=collections.defaultdict(list)
    for r in csv.DictReader((W/'replay.csv').open()):
        if int(r['mask'])&2:groups[r['name']].append(r)
    for s in csv.DictReader((R/'inputs/spec17_prefix.csv').open()):
        name=s['file'].split('.champsimtrace')[0]
        if name not in groups:continue
        rs=groups[name]
        with lzma.open(R/'scratch/traces/spec17'/s['subset']/(s['program']+'.xz')) as f:
            buf=f.read(64*(2+max(int(r['later'])for r in rs)))
        def unpack(i):return struct.unpack_from('<Q8B6Q',buf,64*i)
        for r in rs:
            a=int(r['first']);b=int(r['later'])
            x,y=unpack(a),unpack(b)
            assert x[:9]==y[:9] and x[3:5]==(25,0)
            width=classify(x[5]);size=unpack(a+1)[0]-x[0]
            assert size==unpack(b+1)[0]-y[0]
            tokens=tuple(t for t in x[5:9] if t)
            prior=[]
            for i in (a,b):
                prior.append(next((unpack(j) for j in range(i-1,max(-1,i-64),-1) if 25 in unpack(j)[3:5]),(0,)*15))
            p=prior[0]
            preceding='none'if not p[0] or not prior[1][0] else 'other' if p[:9]!=prior[1][:9] else 'mem' if any(p[9:]) else 'mixed' if p[3:5]!=(25,0) else 'only'
            risk='misc'
            if len(tokens)==1 and tokens[0]in high:risk='sahf'
            elif width==16 and size==3 and len(tokens)==1:risk='verr'
            elif width in (16,32,64) and size>=(3 if width==32 else 4):
                risk='two' if len(tokens)>1 else 'dedup' if size==(3 if width==32 else 4) else 'imm'
            yield [r['name'],r['depth'],r['count'],x[0],a,b,len(tokens),width,size,risk,preceding,' '.join(map(str,tokens)),r['links']]
if __name__=='__main__':
    f=csv.writer(sys.stdout,lineterminator='\n');f.writerow('program depth count example_pc first later n_inputs width length possible prior_flags inputs links'.split())
    f.writerows(rows())
