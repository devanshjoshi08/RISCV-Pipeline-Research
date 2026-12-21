"""Pair RV32 control shapes with three independently simulated prediction modes."""
from pathlib import Path
import csv,sys,hashlib,io
from collections import defaultdict,Counter
d=Path(__file__).resolve().parent
tc=d.parents[1]/'tc'
sys.path.insert(0,str(tc/'cross'))
import measure as mt
from run import inputs
groups=mt.groups+['long']
def op(word):
    code=word&127
    sub=(word>>12)&7
    rd=(word>>7)&31
    if code==111 and not rd:
        disp=(((word>>31)*-1048576)|((word>>12&255)<<12)|((word>>20&1)<<11)|((word>>21&1023)<<1))
        return 'j'+str(disp)
    if code==35:return 's'
    if code==3:return f'l{sub}.{rd}'
    if code in (19,51,55,23):
        high=word>>25 if code==51 or (code==19 and sub in (1,5)) else 0
        kind=0 if code in (55,23) else sub
        return f'a{code}_{kind}_{high}.{rd}'
    return 'x'
def classify(offset,sig):
    if offset<8 or offset>24 or offset%4:return 'other'
    k=offset//4-1
    def simple(a):return all(x[0] in 'als' for x in a)
    if k<=4 and simple(sig[:k]):
        kinds={x[0] for x in sig[:k]}
        if kinds=={'a'}:return 'one_alu'
        return 'one_memory'
    if k<2 or not sig[k-1].startswith('j') or not simple(sig[:k-1]):return 'other'
    jump=int(sig[k-1][1:])
    if not 8<=jump<=20 or jump%4:return 'other'
    r=jump//4-1
    if not simple(sig[k:k+r]):return 'other'
    if k==2 and r==1:
        if sig[0]==sig[2] and sig[0][0] in 'al' and not sig[0].endswith('.0'):
            return 'pair_load' if sig[0][0]=='l' else 'pair_alu'
        return 'pair_other'
    return 'two_longer'
def shapes(paths):
    disk={}
    if not paths:
        for r in csv.DictReader((d/'shapes.csv').open()):
            key=r['program'],int(r['pc'])
            assert key not in disk
            disk[key]=r['signature']
    for i,g in enumerate(groups):
        entry=tc/inputs[g]
        meta={r['program']:r for r in mt.manifest(g)}
        roms={}
        if paths:
            for p,m in meta.items():
                image=(paths[i]/(p+'.rom')).read_bytes()
                assert hashlib.sha256(image).hexdigest()==m['rom_sha256']
                roms[p]=image
        rows=mt.prepare(g,'window')
        if g=='long':
            modes=mt.choices('window',g)
            for (p,m),data in mt.unpack(tc/'cross/window/long.tar.xz',mt.s.programs,modes):
                clean,_=mt.tagged(data,m,'window')
                rows[p,m]=mt.correlate(rows[p,'native'][1],clean)
        mt.s.validate(rows)
        seen=set()
        for b in csv.DictReader((entry/'sites.csv').open()):
            p=b['program'];pc=int(b['pc']);off=int(b['target'])-pc
            assert (p,pc) not in seen
            seen.add((p,pc))
            if paths:
                def word(x):return int.from_bytes(roms[p][x:x+4],'little')
                assert word(pc)==int(b['word'],16)
                signature=' '.join(op(word(pc+4*j)) for j in range(1,10)) if 8<=off<=24 and off%4==0 else ''
            else:signature=disk.pop((p,pc))
            count,taken=int(b['count']),int(b['taken'])
            out=dict(group=g,program=p,pc=pc,offset=off,signature=signature,shape=classify(off,signature.split()),count=count,taken=taken)
            for m in ['raw','exit','both']:
                a=rows[p,m][2][pc]
                assert tuple(a[:2])==(count,taken)
                out[m]=a[2]
            yield out
        assert seen=={(p,pc) for p in meta for pc in rows[p,'native'][2]}
    assert not disk
def report(name,rows,write):
    out=io.StringIO()
    w=csv.DictWriter(out,list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    if write:
        with (d/name).open('x') as f:f.write(out.getvalue())
    else:assert (d/name).read_text()==out.getvalue()
def main(args):
    create=args[:1]==['--write']
    paths=list(map(Path,args[int(create):]))
    assert len(paths)==4 or (not paths and not create)
    ss=list(shapes(paths))
    kinds=['pair_load','pair_alu','pair_other','two_longer','one_alu','one_memory','other']
    pcounts=defaultdict(Counter)
    for row in ss:
        for m in ['raw','exit','both']:
            x=pcounts[row['group'],row['program'],m]
            x[row['shape']]+=row[m]
            x['errors']+=row[m];x['cond']+=row['count']
    records=[];summary=[]
    for g in groups:
        for m in ['raw','exit','both']:
            total=Counter()
            for p in mt.manifest(g):
                k=p['program']
                v=pcounts.pop((g,k,m),Counter())
                assert v['cond']==int(p['conditional'])
                n=int(p['instructions'])
                matched=v['pair_load']+v['pair_alu']
                t=dict(instructions=n,conditionals=v['cond'],errors=v['errors'],matched=matched,**{a:v[a] for a in kinds},
                       above=int(10000*matched>=n))
                total.update(t)
                records.append(dict(group=g,program=k,mode=m,**t))
            summary.append(dict(group=g,mode=m,**total))
    assert not pcounts and len(records)==204
    report('shapes.csv',ss,create);report('images.csv',records,create);report('summary.csv',summary,create)
    print(len(ss),'site shapes, 204 predictor/application counts')
if __name__=='__main__':main(sys.argv[1:])
