"""Independent raw ChampSim 64-byte server trace parser, no code from other lanes."""
from pathlib import Path
import zlib,struct,hashlib,collections,math,statistics,json
trace = (Path(__file__).resolve().parent/'../scratch/traces/server/whiskey.0-16.gzprefix').read_bytes()
assert hashlib.sha256(trace).hexdigest()=='bf555da9aba8adecb3c9074e92453a90c5cdeab4c359149263722c3d3fe76238'
sites={0x21648bf6:[],0x21645955:[]}
m=struct.Struct('<Q8B6Q')
def chunks():
    stream=zlib.decompressobj(31)
    carry=b''; n=0
    for i in range(0,len(trace),65536):
        t=carry+stream.decompress(trace[i:i+65536])
        k=(len(t)//64)*64
        yield n,t[:k]
        carry=t[k:]
        n+=k//64
    assert not stream.eof
for n,t in chunks():
    for pc,g in sites.items():
        p=struct.pack('<Q',pc); i=0
        while (i:=t.find(p,i))>=0:
            if i%64==0:g.append(n+i//64)
            i+=8
total=n+len(t)//64
a,b=sites.values()
lo=min(a+b)-30; hi=max(a+b)+30
records={}
for n,t in chunks():
    if n>hi:break
    for j in range(max(n,lo),min(n+len(t)//64,hi+1)):
        records[j]=m.unpack_from(t,(j-n)*64)
def address(ids):
    return [next((i-j,records[j][0],records[j][11]) for j in range(i-1,i-20,-1) if records[j][11]) for i in ids]
A=address(a); B=address(b)
def summary(ids,h):
    x=[e[2] for e in h]
    y=[records[i][2] for i in ids]
    c=collections.Counter(x)
    co=collections.Counter(zip(x,y))
    return dict(begin=ids[0],end=ids[-1],total=len(ids),taken=sum(y),
        outcomes_sha256=hashlib.sha256(bytes(y)).hexdigest(),
        branch_operands=[list(k) for k in set(records[i][3:9] for i in ids)],
        next_pc={str(u):list(sorted(set(hex(records[i+1][0]) for i in ids if records[i][2]==u))) for u in [0,1]},
        previous_load=[(d,hex(pc),n) for (d,pc),n in collections.Counter((k,p) for k,p,e in h).most_common()],
        load_regs_known=sum(any(records[i-d][3:9]) for i,(d,p,e) in zip(ids,h)),
        distinct_load_addresses=len(c),both_outcomes=sum(bool(co[e,0] and co[e,1]) for e in c),
        majority_misses_per_address=sum(min(co[e,0],co[e,1]) for e in c),
        runs_gap_above_24=1+sum(j-i>24 for i,j in zip(ids,ids[1:])),
        end_of_run_after_outcome=[sum(j-i>24 and records[i][2]==s for i,j in zip(ids,ids[1:])) for s in range(2)],
        exact_load_stores_in_run=sum(any(r in c for r in records[i][9:11]) for i in range(ids[0],ids[-1]+1)),
        near_load_stores_in_run=sum(any(r+d in c for r in records[i][9:11] for d in [4,8,12,16,20,24,28]) for i in range(ids[0],ids[-1]+1)))
pairs={(e[2],f[2]) for e,f in zip(A,B)}
d=[j-i for i,j in zip(a,b)]
print(json.dumps(dict(trace_records=total,coordinates="0-based macro",A=summary(a,A),B=summary(b,B),
                      gap=[min(d),statistics.median(d),max(d)],
                      matching_outcomes=sum(records[i][2]==records[j][2] for i,j in zip(a,b)),
                      ea_intersection=len(set(e[2] for e in A)&set(e[2] for e in B)),
                      unique_pairs=len(pairs),unique_ea_deltas=len({x-y for x,y in pairs}),
                      run_boundary_disagreement=sum((y-x>24)!=(v-u>24) for (x,y),(u,v) in zip(zip(a,a[1:]),zip(b,b[1:]))),
                      distinct_pc_overlap=len({records[i][0] for i in range(a[0],a[-1]+1)}&{records[i][0] for i in range(b[0],b[-1]+1)})),
                 indent=2))
