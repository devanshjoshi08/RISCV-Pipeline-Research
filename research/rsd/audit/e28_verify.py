"""Check counted history capacity, trace coverage and E28 cross-region arithmetic."""
import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import json
import lzma
import re
from statistics import mean,median
import struct

ROOT=Path(__file__).resolve().parents[1]
BUDGETS=(4096,8128,16192)
WIDTHS=(64,128,256)
MODE=(30,31,32,35,37)
METHOD=('tage','loop')
SOURCES=('rv','spec','late')
PROGRAMS={'rv':26,'spec':20,'late':18}


def check(ok,detail):
    if not ok:
        raise ValueError(detail)


def read(filename):
    with (ROOT/filename).open() as f:
        return list(csv.DictReader(f))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def states():
    for row in (ROOT/'proof/results.txt').read_text().splitlines()[:4]:
        expected,f=row.split()
        check(digest(ROOT/'proof'/f)==expected,f)
    recent=(1<<29)-1
    suffix=(1<<22)-1
    patterns=(0,0x15555555,0x2aaaaaaa,0x3fffffff)
    for p in patterns:
        extreme=sum(((p>>(i%2))&1)<<i for i in range(157))
        reps=[(p&suffix)|(x<<22) for x in range(128) if x!=((p>>22)&127)]
        check(len(reps)==127,p)
        reps.extend(extreme^(1<<i) for i in range(29,157))
        reps.append(extreme)
        codes=set()
        outputs=set()
        counts=defaultdict(int)
        for item in reps:
            mismatch=(item^extreme)&((1<<157)-1)
            length=(mismatch&-mismatch).bit_length()-1 if mismatch else 157
            code=((item&recent)|(~p&(1<<29))) if length<30 else p^((157-length)<<22)
            check((code&suffix)==(p&suffix),p)
            codes.add(code)
            outputs.add((item&recent,length))
            counts[length]+=1
        check(len(codes)==len(outputs)==len(reps)==256,p)
        check(sum(counts[i] for i in range(22,29))==127,p)
        check(all(counts[i]==1 for i in range(29,158)),p)
    nonmatching=((1<<22)-4)*256
    for cap in (157,158):
        codes=nonmatching+4*(127+cap-29+1)
        check(codes==(1<<30)+4*(cap-157),cap)
        print('Cap',cap,'required outputs',codes)
    check([63*r+64 for r in WIDTHS]==list(BUDGETS),'budget')
    print('All 1024 short/long outputs witnessed, proof source hashes match.')


def inspect_regions(root,decode):
    available=defaultdict(list)
    for f in json.loads((root/'spec.json').read_text())['files']:
        name,number=re.fullmatch(r'([0-9]+\.\w+)-(\d+)B\.champsimtrace\.xz',f['key']).groups()
        available[name].append((int(number),f['key']))
    check(len(available)==20,'number of programs')
    selected=set()
    for source,folder,choose in [('spec','champ',min),('late','e28',max)]:
        meta={r['program']:r for r in read(folder+'/manifest.csv')}
        files={r['program']:r for r in read(folder+'/sources.csv')}
        expected={p:choose(items)[1] for p,items in available.items() if source=='spec' or min(items)!=max(items)}
        check(expected=={p:r['file'] for p,r in files.items()},source)
        check(set(meta)==set(expected) and len(meta)==PROGRAMS[source],source)
        for p,row in files.items():
            ref=meta[p]
            xz=root/source/(p+'.xz')
            br=root/(source+'branches')/(p+'.br')
            check(xz.stat().st_size==int(row['bytes']) and digest(xz)==row['sha256'],xz)
            check(br.stat().st_size==9*int(ref['conditionals']) and digest(br)==ref['br_sha256'],br)
            check(ref['raw_sha256'] not in selected and int(ref['collisions'])==0,ref)
            selected.add(ref['raw_sha256'])
            if decode:
                check_trace(xz,br,ref)
        print(source,'checked region choices and payload hashes',len(meta),'redecoded',decode)
    print('Single-region programs',sorted(p for p,a in available.items() if min(a)==max(a)))


def check_trace(xz,br,ref):
    # Unpack the first 16 bytes of every 64-byte ChampSim instruction.
    # Source and destination bytes exclude padding when testing read operands.
    decoder=lzma.LZMADecompressor()
    data=xz.read_bytes()
    raw=sha256()
    n=warm=0
    sites=set()
    actual=bytearray()
    layout=struct.Struct('<QBBBB4s48x')
    emit=struct.Struct('<IIB')
    while n<3_000_000:
        chunk=decoder.decompress(data,max_length=64*min(65536,3_000_000-n))
        data=b''
        check(len(chunk)>0 and len(chunk)%64==0,xz)
        raw.update(chunk)
        for addr,isbr,y,d0,d1,src in layout.iter_unpack(chunk):
            n+=1
            if d0!=26 and d1!=26:
                continue
            if d0==6 or d1==6 or 6 in src or 26 not in src:
                continue
            if not (set(src)-{0,26}):
                continue
            if isbr!=1 or y>1:
                raise ValueError((xz,n))
            sites.add(addr)
            warm+=n<=500_000
            actual.extend(emit.pack((addr*4)&0xffffffff,n,y))
    check(n==3_000_000 and raw.hexdigest()==ref['raw_sha256'],xz)
    check(len(sites)==len({(a*4)&0xffffffff for a in sites})==int(ref['sites']),br)
    check(warm==int(ref['warmup']) and actual==br.read_bytes(),br)


def load(root):
    refs={}
    for src in ('spec','late'):
        refs[src]={r['program']:(2_500_000,int(r['conditionals'])-int(r['warmup']))
                   for r in read(('champ' if src=='spec' else 'e28')+'/manifest.csv')}
    rv=[r for r in read('lengths/inputs.csv') if r['cohort'] in ('rvdev','rvnew')]
    refs['rv']={r['program']:(int(r['instructions']),int(r['branches'])) for r in rv}
    new={r['program'] for r in rv if r['cohort']=='rvnew'}
    check(len(new)==8,'holdout')
    if root:
        code=(root/'capacity.hpp').read_text()
        for s in ('std::uint64_t(h) >> (2*width)','width = K+T','rows=1u << K','== 63*rows + 64',
                  'age & ((1u<<(14-K))-1)','bias=rows*8 - 256*loop'):
            check(s in code,s)
        for r in rv:
            p=r['program']
            file,=[f for d in ('trace0','exttrace','trace-unseen') if (f:=root/d/(p+'.br')).exists()]
            check(digest(file)==r['br_sha256'],p)
    out={}
    for src in SOURCES:
        name=src+'-cap.csv'
        if root:
            check((root/name).read_bytes()==(ROOT/'e28'/name).read_bytes(),name)
        allrows=read('e28/'+name)
        data={}
        for r in allrows:
            k=p,b,d,m=r['program'],int(r['bits']),int(r['delay']),int(r['mode'])
            check(p in refs[src] and b in BUDGETS and d in (0,16) and m in MODE,k)
            check(k not in data and int(r['count'])==refs[src][p][1],k)
            check(all(0<=int(r[field])<=int(r['count']) for field in METHOD),k)
            data[k]={f:int(r[f]) for f in METHOD}
        check(len(data)==len(allrows)==30*PROGRAMS[src] and len(refs[src])==PROGRAMS[src],src)
        out[src]=data
    prior=0
    for r in read('lengths/counts.csv'):
        if not (r['cohort'] in ('rvdev','rvnew','spec') and r['schedule']=='2-5-12-30' and
                r['model'] in METHOD and r['encoding'] in ('raw','phase','noage')):
            continue
        mode={'raw':30,'phase':31,'noage':32}[r['encoding']]
        case=(r['program'],4096,int(r['delay']),mode)
        src='spec' if r['cohort']=='spec' else 'rv'
        check(out[src][case][r['model']]==int(r['misses']),r)
        prior+=1
    check(prior==552,prior)
    print('Checked',sum(len(m) for m in out.values()),'input rows and',prior,'small-table anchors.')
    return out,refs,new


def score(data,refs,new):
    def contrast(src,b,d,model='tage',alt=30,names=None,other=None):
        if names is None:
            names=refs[src]
        p=sorted(names)
        a=[data[src][x,b,d,31][model] for x in p]
        y=[data[src][x,b,d,alt][other or model] for x in p]
        diff=[(i-j)*1000/refs[src][k][0] for k,i,j in zip(p,a,y)]
        delta=sum(a)-sum(y)
        lo=[mean(diff[:i]+diff[i+1:]) for i in range(len(diff))]
        signs=[sum(x<0 for x in diff),diff.count(0),sum(x>0 for x in diff)]
        return [len(p),sum(a),sum(y),delta,mean(diff),*signs,max(lo),min(lo),median(diff)]
    output=read('e28/summary.csv')
    keys=set()
    for row in output:
        key=row['dataset'],int(row['bits']),int(row['delay']),row['model'],int(row['against'])
        check(key not in keys and key[-1] in (30,32,35,37),key)
        keys.add(key)
        expected=contrast(*key)
        for field,val in zip('n phase baseline difference dMPKI wins ties losses without_best'.split(),expected):
            check(abs(float(row[field])-val)<=0.00000500001,(key,field,val,row[field]))
    check(len(keys)==144,len(keys))
    print('All',len(keys),'aggregate contrasts and best-case deletions verified.')
    print('Each line gives phase minus raw, wins/ties/losses, mean and median MPKI, leave-one-out MPKI,',
          'then phase minus no-age, fixed, packed, raw plus loop and phase plus loop minus raw plus loop.')
    for src,names,tag in [('rv',refs['rv'],'RV26'),('rv',new,'RV8'),('spec',refs['spec'],'first20'),
                          ('spec',refs['late'],'paired18'),('late',refs['late'],'later18')]:
        for b in BUDGETS:
            for d in (0,16):
                n,a,y,delta,avg,w,t,l,hi,lo,med=contrast(src,b,d,names=names)
                extra=[contrast(src,b,d,alt=alt,names=names)[3] for alt in (32,35,37)]
                extra+=[contrast(src,b,d,names=names,other='loop')[3],contrast(src,b,d,names=names,model='loop')[3]]
                print(tag,b,d,f'{delta:+}',f'{w}/{t}/{l}',f'{avg:+.5f}',f'{med:+.5f}',
                      f'[{lo:+.5f},{hi:+.5f}]',*(f'{x:+}' for x in extra))
    for d in (0,16):
        print('Paired earliest and latest at 4096 delay',d)
        for p in sorted(refs['late']):
            def gap(src,m):
                return data[src][p,4096,d,31]['tage']-data[src][p,4096,d,m]['tage']
            print(p,*[gap(src,30) for src in ('spec','late')],'vs no age',gap('late',32),'vs fixed',gap('late',35))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path,nargs='?',help='optional RSD scratch tree including spec.json')
    parser.add_argument('--decode',action='store_true',help='independently decode all selected ChampSim windows')
    args=parser.parse_args()
    states()
    data,refs,new=load(args.root)
    score(data,refs,new)
    if args.root:
        inspect_regions(args.root,args.decode)
