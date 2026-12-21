"""Package and independently parse the synthetic runs and wiring sensitivities."""
import csv,hashlib,sys,shutil,re
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'audit'),str(here.parents[1]/'discovery')]
import verify,records
assert __debug__
refs,sets,streams=verify.references()
sets['patterns']=[]
for b,r in zip(verify.read_csv(here/'branches.csv'),verify.read_csv(here/'reference.csv'),strict=True):
    p=b['program']
    period,n=map(int,re.fullmatch(r'p(\d+)n(\d+)',p).groups())
    assert b['instructions']==r['instructions'] and p==r['program']
    assert int(b['conditional'])==(n+1)*48
    seq=b''.join(f"4156 {int((j%period==0)^(j==n))}\n".encode() for j in range(n+1))*48
    streams[p]=hashlib.sha256(seq).hexdigest()
    regs=[int(x,16) for x in r['x0_through_x31'].split()]
    assert len(regs)==32 and regs[8]==seq.count(b' 0\n') and regs[10]==0x600d0001 and int(r['corrupt_a0'],16)==0
    refs[p]=(regs+[0x1004]+[0]*32,b);sets['patterns'].append(p)
assert len(sets['patterns'])==12
def folder(k):return here.parent/'parity' if k.startswith('wire_') else here
def record(k,source):
    dst=folder(k)
    data=verify.read_csv(source/k/'summary.csv')
    tasks={verify.key(r):r for r in data}
    assert len(tasks)==len(data)==len(list((source/k).glob('*/sim.log')))
    records.make(dst/(k+'.tar.xz'),tasks,source/k)
    shutil.copyfile(source/k/'summary.csv',dst/(k+'.csv'))
def check(k):
    dst=folder(k)
    expected=verify.jobs(sets[k.split('_')[-1]],['ct30','ct31','ct38','ct39','cl30'] if k=='patterns' else ['ct30','ct38'])
    rows=verify.read_csv(dst/(k+'.csv'))
    assert list(map(verify.key,rows))==expected
    rtl=k=='rtl_patterns'
    if rtl:
        main={verify.key(r):r for r in verify.read_csv(here/'patterns.csv')}
    with verify.archive(dst/(k+'.tar.xz')) as load:
        for job,r in zip(expected,rows,strict=True):
            row,log,stream=verify.parse(job,load(job),refs,rtl)
            verify.same(r,row,job)
            if rtl:
                verify.same(main[job],row,job)
                assert streams[r['program']]==stream
    print(k,len(rows),'jobs verified',sum(int(r['instructions']) for r in rows),'instructions')
if __name__=='__main__':
    for k in ['patterns','rtl_patterns','wire_new','wire_patterns','wire_eight','wire_dev']:
        if len(sys.argv)>1:record(k,Path(sys.argv[1]))
        check(k)
