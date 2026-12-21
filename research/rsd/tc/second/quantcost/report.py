"""Offline reconciliation of pins, mapped areas, group delays and SAT evidence."""
import argparse
import csv
import gzip
from hashlib import sha256
import io
from pathlib import Path
import re
from build import HERE,JOBS,ENC


def data(file):
    with Path(file).open() as f:
        return list(csv.DictReader(f))


def encoded(rows):
    out=io.StringIO()
    w=csv.DictWriter(out,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def summary(d):
    cost=data(d/'cost.csv')
    paths=data(d/'paths.csv')
    assert [r['design'] for r in cost]==JOBS
    for f,cur in [('cost.csv',cost),('paths.csv',paths)]:
        assert [r for r in data(ENC/f) if r['design'] in JOBS[:4]]==[
            r for r in cur if r['design'] in JOBS[:4]],f
    rows=[]
    for r in cost:
        name=r['design']
        entries=[x for x in paths if x['design']==name]
        assert len(entries)==67==len({(x['source'],x['target']) for x in entries})
        assert all(x['design_extrapolated']==x['design_overloaded']=='0' for x in entries)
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
    for original,row in zip(data(ENC/'summary.csv')[:4],rows):
        assert all(row[k]==v for k,v in original.items())
    return encoded(rows)


def audit_logs(d):
    def get(name):
        s=gzip.decompress((d/(name+'.log.gz')).read_bytes()).decode()
        assert 'ERROR:' not in s
        return s
    def split(s):
        sections=re.split(r'^==== (\w+) ====$',s,flags=re.M)
        return dict(zip(sections[1::2],sections[2::2]))
    proofs=split(get('proof'))
    assert list(proofs)==['gates_'+n for n in JOBS]+['direct','check']
    ok='SAT proof finished - no model found: SUCCESS!'
    assert all(t.count(ok)==1 for t in proofs.values()) and get('patch').count(ok)==1
    sections=split(get('map'))
    assert list(sections)==JOBS
    for r in data(d/'cost.csv'):
        part=sections[r['design']]
        assert float(re.search(r'Chip area for module.*?:\s*([.\d]+)',part)[1])==float(r['area_um2'])
        abc=re.search(r'ABC: WireLoad = "none".*Gates =\s*(\d+).*Area =\s*([.\d]+).*Delay =\s*([.\d]+) ps',part)
        assert int(abc[1])==int(r['gates']) and abc[3]==r['delay_ps']
        assert abs(float(abc[2])-float(r['area_um2']))<.011


def masks():
    rows=[]
    for n in range(12,65):
        x=(1<<n) if n<64 else 0
        # A witness with its first mismatch at n, or no mismatch at all.
        q=sum((int((x^(x>>12))&((1<<(21+4*i))-1)==0)<<i) for i in range(8))
        assert q==sum(1<<i for i in range(8) if n>=33+4*i)
        b=159-min(n,63) if n>=32 else 0
        v=q<<24
        diff=v^(v>>1)
        tag=(diff^(diff>>9)^(diff>>18)^(diff>>27))&511
        rows.append(dict(first_mismatch_or_64=n,literal_xor_hex=f'{b:02x}',
                         quantized_xor_hex=f'{q:02x}',quantized_tag_delta_hex=f'{tag:03x}'))
    assert len({r['literal_xor_hex'] for r in rows})==33
    assert len({r['quantized_xor_hex'] for r in rows})==9
    assert len({r['quantized_tag_delta_hex'] for r in rows})==9
    return encoded(rows)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--generate',action='store_true',help='run in scratch after mapping and proofs')
    a=ap.parse_args()
    d=Path.cwd() if a.generate else HERE
    result={'summary.csv':summary(d),'masks.csv':masks()}
    if a.generate:
        assert d.resolve()!=HERE
        for f,content in result.items():
            (d/f).write_bytes(content)
        for k in ['map','proof','patch']:
            (d/(k+'.log.gz')).write_bytes(gzip.compress((d/(k+'.log')).read_bytes(),mtime=0))
        files=['cone.sv','literal.sv','quantized.sv','views.svh','oracle.svh','direct.sv','check.sv',
               'project.svh','patch_miter.sv','map.ys','proof.ys','patch.ys','cells.lib','cells.lef','cells.v']
        files+=[n+'.v' for n in JOBS]
        (d/'digests.txt').write_text(''.join(f'{sha256((d/f).read_bytes()).hexdigest()}  {f}\n' for f in files))
    for f,content in result.items():
        assert content==(d/f).read_bytes()
    audit_logs(d)
    print('PASS six gate equivalences, direct 32-bit view, mapped keys and simulator function')
    print(result['summary.csv'].decode(),end='')


if __name__=='__main__':
    main()
