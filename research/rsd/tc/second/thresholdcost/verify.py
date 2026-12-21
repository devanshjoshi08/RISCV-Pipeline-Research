"""Reconcile all seven static maps, nine SAT proofs and all threshold mask effects."""
import argparse
import gzip
import re
from pathlib import Path
from hashlib import sha256
from flow import HERE,QC,build,report,JOBS,PATCH,PIN

FILES=['cone.sv','literal.sv','quantized.sv','threshold.sv','threshold.svh','oracle.svh',
       'sim.svh','direct.sv','check.sv','map.ys','proof.ys','cells.lib','cells.lef','cells.v']
FILES+=[n+'.v' for n in JOBS]


def verify_logs(d):
    def parts(name,expected):
        s=gzip.decompress((d/(name+'.log.gz')).read_bytes()).decode()
        assert 'ERROR:' not in s and 'Yosys 0.72 (git sha1 fef57373c' in s
        z=re.split(r'^==== (\w+) ====$',s,flags=re.M)
        assert z[1::2]==expected
        return dict(zip(z[1::2],z[2::2]))
    proof=parts('proof',['gates_'+n for n in JOBS]+['direct','check'])
    for name,part in proof.items():
        flag='trigger' if name.startswith('gates_') else 'bad'
        assert part.count('SAT proof finished - no model found: SUCCESS!')==1
        assert "Final proof equation: \\"+flag+" = 1'0" in part
    sections=parts('map',JOBS)
    for r in report.data(d/'cost.csv'):
        part=sections[r['design']]
        area=float(r['area_um2'])
        assert float(re.search(r'Chip area for module.*?:\s*([.\d]+)',part)[1])==area
        abc=re.search(r'ABC: WireLoad = "none".*Gates =\s*(\d+).*Area =\s*([.\d]+).*Delay =\s*([.\d]+) ps',part)
        assert int(abc[1])==int(r['gates']) and abc[3]==r['delay_ps'] and abs(area-float(abc[2]))<.011
        pair=re.search(r'ABC: Start-point = [^ ]+ \(([^)]+)\).*?End-point = [^ ]+ \(([^)]+)\)',part)
        assert [p.replace(chr(92),'').replace(' ','') for p in pair.groups()]==[r['start'],r['end']]


def verify_pins(d):
    def get(root):
        return {f:h for h,f in (l.split() for l in (root/'digests.txt').read_text().splitlines())}
    vals=get(d)
    assert set(vals)==set(FILES)
    for name,h in get(QC).items():
        if name in FILES and name not in ('check.sv','direct.sv','map.ys','proof.ys'):
            assert vals[name]==h,name
    for name in ('threshold.svh','direct.sv','check.sv'):
        assert vals[name]==sha256((HERE/name).read_bytes()).hexdigest()
    assert sha256(PATCH.read_bytes()).hexdigest()==PIN
    sim=(HERE/'threshold.svh').read_text().replace('tc_threshold','tc_project32')
    assert sim.rstrip() in PATCH.read_text() and vals['sim.svh']==sha256(sim.encode()).hexdigest()


def alias_check():
    def key(x):
        row=tag=0
        for j in range(32):
            b=(x>>j)&1
            row^=b<<(j%8)
            tag^=(b^((x>>((j+1)%32))&1))<<(j%9)
        return row,tag
    def match(x):
        return x>>12==x&0xfffff
    words={i|(i<<12)|((i&255)<<24) for i in range(4096)}
    others={x^0x60000000 for x in words}
    assert len(others)==len(words)==4096 and words.isdisjoint(others)
    assert all(map(match,words)) and not any(map(match,others))
    for x in words:
        r,t=key(x)
        assert key(x^0x60000000)==(r^0x60,t^0x00a)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--generate',action='store_true',help='only in the scratch mapping directory')
    a=p.parse_args()
    d=Path.cwd() if a.generate else HERE
    build.JOBS[:]=JOBS
    result=report.summary(d)
    if a.generate:
        assert d!=HERE
        (d/'summary.csv').write_bytes(result)
        for k in ['map','proof']:
            (d/(k+'.log.gz')).write_bytes(gzip.compress((d/(k+'.log')).read_bytes(),mtime=0))
        (d/'digests.txt').write_text(''.join(f'{sha256((d/f).read_bytes()).hexdigest()}  {f}\n' for f in FILES))
    assert (d/'summary.csv').read_bytes()==result
    for f in ('cost.csv','summary.csv','paths.csv'):
        rows=report.data(d/f)
        assert report.data(QC/f)==[r for r in rows if r['design']!='threshold']
    verify_pins(d)
    verify_logs(d)
    alias_check()
    print('PASS six baseline maps and paths, seven gate equivalences, direct and simulator view, mapped keys, 4,096 alias pairs')
    print(result.decode(),end='')


if __name__=='__main__':
    main()
