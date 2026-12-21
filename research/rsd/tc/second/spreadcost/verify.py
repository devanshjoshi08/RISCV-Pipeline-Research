"""Reconcile the static maps, load repair, SAT evidence and periodic key counts."""
import argparse
import gzip
import re
from pathlib import Path
from hashlib import sha256
from family import enumerate_keys
from flow import HERE,QC,TH,build,report,JOBS,PATCH,PIN

ALL=JOBS+['resized']
LOCAL=['spread.svh','complete.svh','replace.svh','direct.sv','check.sv','family.sv','compare.sv']
FILES=['cone.sv','literal.sv','quantized.sv','threshold.sv','spread.sv','complete.sv','oracle.svh',
       'project.svh','views.svh','sim.sv','map.ys','proof.ys','repair.ys','cells.lib','cells.lef','cells.v']
FILES+=LOCAL+[n+'.v' for n in ALL]


def verify_logs(d):
    def parts(name,expected):
        s=gzip.decompress((d/(name+'.log.gz')).read_bytes()).decode()
        assert 'ERROR:' not in s and 'Yosys 0.72 (git sha1 fef57373c' in s
        z=re.split(r'^==== (\w+) ====$',s,flags=re.M)
        assert z[1::2]==expected
        return dict(zip(z[1::2],z[2::2]))
    proof=parts('proof',['gates_'+n for n in ALL]+['direct','family','check','compare'])
    for name,part in proof.items():
        flag='trigger' if name.startswith('gates_') else 'bad'
        assert part.count('SAT proof finished - no model found: SUCCESS!')==1
        assert "Final proof equation: \\"+flag+" = 1'0" in part
    sections=parts('map',JOBS)
    for r in report.data(d/'cost.csv'):
        if r['design']=='resized':
            log=gzip.decompress((d/'repair.log.gz').read_bytes()).decode()
            assert 'ERROR:' not in log and 'mapped_resized' in log
            assert float(re.search(r'Chip area for module.*?:\s*([.\d]+)',log)[1])==float(r['area_um2'])
            assert r['delay_ps']==r['start']==r['end']==''
            continue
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
    for name,h in get(TH).items():
        if name in FILES and name not in ('check.sv','direct.sv','map.ys','proof.ys'):
            assert vals[name]==h,name
    for name in LOCAL:
        assert vals[name]==sha256((HERE/name).read_bytes()).hexdigest()
    assert sha256(PATCH.read_bytes()).hexdigest()==PIN
    assert sha256((QC.parent/'quant/patch.py').read_bytes()).hexdigest()=='40e28f6e52e683fa414ba0fa2137989fdc249e3f7c1ba745c054a42bde77fe47'
    for name in ['project.svh','views.svh']:
        assert vals[name]==get(QC)[name]


def summary(d):
    cost=report.data(d/'cost.csv')
    paths=report.data(d/'paths.csv')
    assert [r['design'] for r in cost]==ALL
    rows=[]
    for r in cost:
        name=r['design']
        entries=[x for x in paths if x['design']==name]
        assert len(entries)==67==len({(x['source'],x['target']) for x in entries})
        assert all(x['design_extrapolated']==x['design_overloaded']==('1' if name=='complete' else '0') for x in entries)
        row=dict(design=name,area_um2=r['area_um2'],abc_ps=r['delay_ps'])
        for key,src,dst in [
                ('history_read','history','read_keys'),('prediction_read','predicted_bit','read_keys'),
                ('fetch_enable_read','fetch_enable','read_keys'),('saved_read','saved','read_keys'),
                ('all_training','','write_keys'),('all_outputs','',''),
                ('all_read','','read_keys'),('raw_or_encoded_update','','updated'),
                ('read32','','read_keys_32'),('train32','','write_keys_32')]:
            selected=[x for x in entries if (not src or src==x['source']) and x['target'].startswith(dst)]
            row[key+'_ps']=max(selected,key=lambda x:float(x['ps']))['ps']
        rows.append(row)
    before,after=cost[-2:]
    assert before['design']=='complete' and after['design']=='resized'
    assert before['gates']==after['gates']
    assert abs(float(after['area_um2'])-float(before['area_um2'])-1.064)<1e-6
    net,=report.data(d/'repair.csv')
    assert net['driver']=='NOR4_X1' and net['new_driver']=='NOR4_X2'
    assert int(net['sinks'])==8 and int(net['json_net'])==857
    assert float(net['max_fF'])==10.4713 < float(net['load_fF'])==13.245649 < float(net['new_max_fF'])==20.9045
    return report.encoded(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--generate',action='store_true',help='only in the scratch mapping directory')
    a=p.parse_args()
    d=Path.cwd() if a.generate else HERE
    result=summary(d)
    counts=report.encoded(enumerate_keys())
    if a.generate:
        assert d!=HERE
        (d/'summary.csv').write_bytes(result)
        (d/'family.csv').write_bytes(counts)
        for k in ['map','proof','repair']:
            (d/(k+'.log.gz')).write_bytes(gzip.compress((d/(k+'.log')).read_bytes(),mtime=0))
        (d/'digests.txt').write_text(''.join(f'{sha256((d/f).read_bytes()).hexdigest()}  {f}\n' for f in FILES))
    assert (d/'summary.csv').read_bytes()==result
    for f in ('cost.csv','summary.csv','paths.csv'):
        rows=report.data(d/f)
        assert report.data(TH/f)==[r for r in rows if r['design'] in JOBS[:-2]]
    verify_pins(d)
    verify_logs(d)
    assert counts==(d/'family.csv').read_bytes()
    print('PASS seven prior maps, single-cell repair, ten gate checks, four SAT invariants, 131,072 seed/distance pairs')
    print(result.decode(),end='')


if __name__=='__main__':
    main()
