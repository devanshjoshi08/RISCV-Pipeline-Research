"""Independently pair corrected hardware runs with TAGE software and E24 outcomes."""
from pathlib import Path
import csv,re,tarfile,hashlib,sys
root=Path(__file__).resolve().parents[1]
if not __debug__: raise RuntimeError('checks required')
def load(f):
    with (root/f).open() as data:
        return {(r['program'],r['model']+r['mode']):r for r in csv.DictReader(data)}
def stream(stage):
    with tarfile.open(root/f'e{stage}/records.tar.xz','r|xz') as archive:
        for entry in archive:
            file=entry.name
            if not file.endswith('/sim.log'):continue
            name,job,_=file.split('/')
            if name not in ('rtlorig','rtlunseen','hardNew','hardDev'):continue
            text=archive.extractfile(entry).read()
            key=tuple(job.rsplit('_',1))
            h=hashlib.sha256()
            count=bad=0
            for pc,pred,y in re.findall(rb'\nSITE (\d+) \d+ ([01]) ([01])',text):
                count+=1;bad+=pred!=y;h.update(pc+b' '+y+b'\n')
            reads=int(re.search(rb'\nE24_COUNTS (\d+)',text)[1])
            assert b'prediction mismatch' not in text and b'Assertion failed' not in text
            yield key,(h.digest(),count,bad,reads)
def audit():
    records={}
    for suffix in ('Dev','New'):
        r=load(f'e29/hard{suffix}.csv')
        expected=load(f'e27/guard{suffix}.csv')
        assert r=={k:v for k,v in expected.items() if k[1] in ('ct30','ct31')}
        records.update(r)
    ref=dict(stream(24));assert len(ref)==len(records)==52
    total=events=0
    for key,(digest,count,bad,reads) in stream(29):
        r=records.pop(key)
        assert ref.pop(key)[:2]==(digest,count)
        assert count==int(r['conditional']) and bad==int(r['direction_miss'])
        assert reads==int(r['reads'])==2*int(r['cycles'])
        total+=reads;events+=count
    assert not ref and not records
    print('52 E27 summaries matched,',total,'RSD hardware/software comparisons,',events,'retired conditional PCs and outcomes matched E24.')
if __name__=='__main__':audit()
