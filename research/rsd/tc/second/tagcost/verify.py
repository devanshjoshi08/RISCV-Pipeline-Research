"""Reconcile all seven static maps, ten SAT proofs and eligible tag assignments."""
import argparse
import gzip
import re
from pathlib import Path
from hashlib import sha256
from family import enumerate_keys
from flow import HERE,QC,SP,build,report,JOBS,PATCH,PIN

FILES=['cone.sv','literal.sv','quantized.sv','tag.sv','tag.svh','oracle.svh',
       'sim.sv','compare.sv','family.sv','check.sv','map.ys','proof.ys','cells.lib','cells.lef','cells.v']
FILES+=[n+'.v' for n in JOBS]


def verify_logs(d):
    def parts(name,expected):
        s=gzip.decompress((d/(name+'.log.gz')).read_bytes()).decode()
        assert 'ERROR:' not in s and 'Yosys 0.72 (git sha1 fef57373c' in s
        z=re.split(r'^==== (\w+) ====$',s,flags=re.M)
        assert z[1::2]==expected
        return dict(zip(z[1::2],z[2::2]))
    proof=parts('proof',['gates_'+n for n in JOBS]+['family','check','compare'])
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
    for name in ('tag.svh','compare.sv','check.sv','family.sv'):
        assert vals[name]==sha256((HERE/name).read_bytes()).hexdigest()
    assert sha256(PATCH.read_bytes()).hexdigest()==PIN
    pins={
      'quant/patch.py':'40e28f6e52e683fa414ba0fa2137989fdc249e3f7c1ba745c054a42bde77fe47',
      'quant/with_loop.py':'1f331c55380b1cc9a556c73711f773c332512fd14e0269ed292fe68c6a151160',
      'loop/guard.py':'1513e51b30ccefa875883408b84a9b632b7f4be58899ef74e7935a0aedcc5ece',
      'loop/patch.py':'ef8eb5388463b025c1d33fad4c18a7c241446bccf2373497865e89f94738fd18'}
    assert all(sha256((HERE.parent/f).read_bytes()).hexdigest()==h for f,h in pins.items())
    for n in JOBS[:-1]:
        assert vals[n+'.v']==get(SP)[n+'.v']


def compare(d):
    # Reuse the original and corrected maps of Complete after reproducing all six
    # controls under identical synthesis. Keep the overload flag in the table.
    rows=[]
    for loc,n in [(d,'raw'),(d,'literal'),(SP,'spread'),(SP,'complete'),(SP,'resized'),(d,'tag')]:
        def row(file):
            r,=[x for x in report.data(loc/file) if x['design']==n]
            return r
        cost=row('cost.csv')
        group=row('summary.csv')
        flags={(x['design_overloaded'],x['design_extrapolated']) for x in report.data(loc/'paths.csv') if x['design']==n}
        assert flags==({('1','1')} if n=='complete' else {('0','0')})
        assert cost['area_um2']==group['area_um2'] and cost['delay_ps']==group['abc_ps']
        rows.append(dict(design=n,gates=cost['gates'],area_um2=group['area_um2'],abc_ps=group['abc_ps'],
                         overloaded=int(n=='complete'),all_read_ps=group['all_read_ps'],
                         all_training_ps=group['all_training_ps'],updated_ps=group['raw_or_encoded_update_ps']))
    return report.encoded(rows)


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
        assert report.data(QC/f)==[r for r in rows if r['design']!='tag']
    verify_pins(d)
    verify_logs(d)
    for name,content in [('compare.csv',compare(d)),('family.csv',report.encoded(enumerate_keys()))]:
        if a.generate: (d/name).write_bytes(content)
        assert content==(d/name).read_bytes()
    print('PASS six baseline maps and paths, seven gate equivalences, mapped, simulator and family checks, 131,072 pairs')
    print(result.decode(),end='')


if __name__=='__main__':
    main()
