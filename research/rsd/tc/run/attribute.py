"""Pair retired branch records by ordinal. Group by the actual P12 input at fetch."""
import csv,sys,lzma,tarfile,re,itertools
from pathlib import Path
from collections import Counter,defaultdict
here=Path(__file__).resolve().parent
assert __debug__
with (here/'../unseen/audit.csv').open() as f: inputs={r['program']:r for r in csv.DictReader(f)}
def events():
    with tarfile.open(here/'rtlnew.tar.xz','r|xz') as t:
        for e in t:
            if e.name.endswith('sim.log'):
                name=e.name.split('/')[0]
                yield name,t.extractfile(e).read()
def fields(data):
    for match in re.finditer(rb'^SITE (\d+) (\d+) ([01]) ([01])$',data,re.M):
        yield tuple(map(int,match.groups()))
def kind(h):
    pattern=((h&4095)*0x1001001)&0x3fffffff
    if (h^pattern)&0x3fffff:return 'ordinary',0,h
    if (h^pattern)>>29:return 'marker',0,h
    age=157-((h^pattern)>>22)
    if age==157:return 'saturated',0,pattern
    p=next(i for i in (1,2,3,4,6,12) if ((pattern^(pattern<<i))&((1<<30)-(1<<i)))==0)
    return 'active',p,pattern
def main():
    fn=here/'regions.xz'
    if len(sys.argv)>1:
        fn.write_bytes(lzma.compress(b''.join((Path(sys.argv[1])/(p+'.phase')).read_bytes() for p in inputs)))
    tags=lzma.decompress(fn.read_bytes())
    bins={}
    for p,r in inputs.items():
        n=int(r['conditional']);bins[p],tags=tags[:n],tags[n:]
        assert [bins[p].count(i) for i in range(4)]==[int(r[k+'_cond']) for k in ('boot','setup_and_driver','kernel','finish')]
    assert not tags
    write=csv.writer(sys.stdout,lineterminator='\n').writerow
    write('program region type least_period retired word_changed decoded29_mismatch raw_misses p12_misses corrected regressed'.split())
    todo={}
    for job,data in events():
        p,mode=job.rsplit('_',1)
        todo[p,mode]=data
        if (p,'ct30') not in todo or (p,'ct38') not in todo:continue
        raw=fields(todo.pop((p,'ct30')));test=fields(todo.pop((p,'ct38')))
        groups=defaultdict(lambda:[0]*7)
        for a,b,i in zip(raw,test,bins.pop(p),strict=True):
            pc,x,old,y=a;site,h,new,z=b
            assert pc==site and y==z
            family,period,decode=kind(h)
            r=groups[i,family,period]
            r[0]+=1;r[1]+=x!=h;r[2]+=(x^decode)&0x1fffffff!=0
            r[3]+=y!=old;r[4]+=y!=new
            r[5]+=old!=y==new;r[6]+=new!=y==old
        for (i,family,period),v in sorted(groups.items()):
            assert v[3]-v[4]==v[5]-v[6]
            write([p,['boot','driver','kernel','finish'][i],family,period,*v])
    assert not todo and not bins
if __name__=='__main__':main()
