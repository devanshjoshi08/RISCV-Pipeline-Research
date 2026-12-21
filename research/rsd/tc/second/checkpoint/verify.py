"""Offline audit of reported checkpoints, optionally against a scratch reconstruction."""
from pathlib import Path
from decimal import Decimal as D
import argparse
import csv
import gzip
import hashlib
import io
import re
from measure import JOBS,HERE

def read(d,name):
    with (d/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def check(d):
    rows=read(d,'area')
    areas={r['design']:r for r in rows}
    assert list(areas)==[n for _,_,n in JOBS]
    paths,cells=read(d,'paths'),read(d,'cells')
    proofs=gzip.decompress((d/'proof.log.gz').read_bytes()).decode()
    mapped=gzip.decompress((d/'map.log.gz').read_bytes()).decode()
    tests=(d/'compare.txt').read_text().splitlines()
    assert len(tests)==5
    def sections(log):
        parts=re.split(r'^==== (\w+) ====$',log,flags=re.M)
        assert parts[1::2]==list(areas)
        return dict(zip(parts[1::2],parts[2::2]))
    proof,logs=sections(proofs),sections(mapped)
    for mod,width,name in JOBS:
        a=areas[name]
        assert 'ERROR:' not in logs[name]+proof[name]
        assert proof[name].count('SAT proof finished - no model found: SUCCESS!')==1
        assert D(re.search(r'Chip area for module.*?:\s*([.\d]+)',logs[name])[1])==D(a['area_um2'])
        assert re.search(r'ABC: WireLoad = "none".*Delay =\s*([.\d]+) ps',logs[name])[1]==a['abc_ps']
        if mod=='RegFile':
            assert f'PASS width={width} tuples=4096 valid=2048 same_row_read_write=32' in tests
        c=[r for r in cells if r['design']==name]
        assert len(set(r['cell'] for r in c))==len(c)
        assert sum(int(r['count']) for r in c)==int(a['cells'])
        assert sum(D(r['area_um2']) for r in c)==D(a['area_um2'])
        ff,=[r for r in c if r['cell']=='DFF_X1']
        assert int(a['flops'])==int(ff['count'])==width*(33 if mod=='RegFile' else 1)
        assert D(ff['area_um2'])==D(a['flop_um2'])==D('4.522')*int(ff['count'])
        assert abs(D(a['clock_fF'])-D('0.949653')*int(ff['count']))<D('.00051')
        assert sum(D(a[k+'_um2']) for k in ['flop','decode','write','read','shared','live'])==D(a['area_um2'])
        assert a['over_cap']==a['over_slew']==a['extrapolated']=='0'
        p=[r for r in paths if r['design']==name]
        assert len(p)==len(set((r['source'],r['destination']) for r in p))==(7 if mod=='RegFile' else 6)
        for r in p:
            assert abs(D(r['ps'])-D(r['arrival_ps'])-D(r['setup_ps']))<=D('.01')
    return areas

def totals(areas):
    parallel={r['design']:r for r in read(HERE.parent/'parallel','summary')}
    result=[]
    for label,key,files,lives in [
        ('raw','raw',['file80'],['live64']),('long','long',['file80'],['live64']),
        ('joint','joint',['file80'],['live64']),('extra','extra',['file87'],['live71']),
        ('extra_separate','extra',['file80','file7'],['live64','live7'])]:
        file=sum(D(areas[d]['area_um2']) for d in files)
        live=sum(D(areas[d]['area_um2']) for d in lives)
        logic=D(parallel[key]['area_um2'])
        result.append(dict(mode=label,file_um2=file,live_um2=live,logic_um2=logic,separate_sum_um2=file+live+logic,
                           flops=sum(int(areas[d]['flops']) for d in files+lives)))
    out=io.StringIO()
    w=csv.DictWriter(out,list(result[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(result)
    return out.getvalue().encode()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',nargs='?',type=Path)
    p.add_argument('--print-totals',action='store_true')
    a=p.parse_args()
    summary=totals(check(HERE))
    if a.print_totals:
        print(summary.decode(),end='')
        return
    assert summary==(HERE/'totals.csv').read_bytes()
    if a.work:
        assert summary==totals(check(a.work))
        for f in ['area.csv','cells.csv','paths.csv','digests.txt','compare.txt']:
            assert (a.work/f).read_bytes()==(HERE/f).read_bytes(),f
        for line in (HERE/'digests.txt').read_text().splitlines():
            h,f=line.split()
            assert hashlib.sha256((a.work/f).read_bytes()).hexdigest()==h,f
    print('PASS all eight mapped transition checks and five 4096-tuple comparisons')
    print(summary.decode(),end='')

if __name__=='__main__':
    main()
