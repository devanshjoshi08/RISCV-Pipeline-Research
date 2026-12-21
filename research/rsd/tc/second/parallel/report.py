"""Check archived proof and delay logs. Optionally import two new raw mapping directories."""
from pathlib import Path
import csv,sys,gzip,io,json,hashlib
here=Path(__file__).resolve().parent
assert __debug__
def rows(p):
    return list(csv.DictReader(p.open()))
def pack(src,out,bucket):
    for key in ('map','equiv'):
        (out/f'{bucket}_{key}.log.gz').write_bytes(gzip.compress((src/f'{key}.log').read_bytes(),mtime=0))
    for f in ['paths.csv','cost.csv']:
        (out/f'{bucket}_{f}').write_bytes((src/f).read_bytes())
    with (out/f'{bucket}_evidence.txt').open('w') as dest:
        for f in ['cone.sv','reference.sv','map.ys','equiv.ys']+(['test.sv','gtest.sv'] if bucket=='counter' else []):
            print(hashlib.sha256((src/f).read_bytes()).hexdigest(),f,file=dest)
        for row in rows(src/'cost.csv'):
            name=row['design']
            cells=json.loads((src/(name+'.json')).read_text())['modules']['mapped_'+name]['cells']
            assert all('FF' not in c['type'] and 'DL' not in c['type'] for c in cells.values())
            assert all(x not in ('x','z') for c in cells.values() for vec in c['connections'].values() for x in vec)
            print(name,len(cells),'combinational cells',file=dest)
def table():
    for bucket,names in [('shared',['raw','long','joint']),('counter',['extra'])]:
        if len(sys.argv)>1:
            pack(Path(sys.argv[1 if bucket=='shared' else 2]),Path(sys.argv[3]),bucket)
        d=here if len(sys.argv)==1 else Path(sys.argv[3])
        for key in ['map','equiv']:
            log=gzip.decompress((d/f'{bucket}_{key}.log.gz').read_bytes())
            assert b'ERROR:' not in log
            if key=='equiv':
                assert log.count(b'SAT proof finished - no model found: SUCCESS!')==2*len(names)
            else:assert log.count(b'ABC: WireLoad')==len(names)
        cost=rows(d/f'{bucket}_cost.csv')
        assert [r['design'] for r in cost]==names
        paths=rows(d/f'{bucket}_paths.csv')
        assert all(r['design_overloaded']==r['design_extrapolated']=='0' for r in paths)
        for c in cost:
            name=c['design']
            out=dict(design=name,area_um2=c['area_um2'],abc_ps=c['delay_ps'])
            for col,src,dst in [('history_read','history','read_keys'),('prediction_read','predicted_bit','read_keys'),
                           ('fetch_enable_read','fetch_enable','read_keys'),('saved_read','saved','read_keys'),
                           ('all_training','','write_keys'),('all_outputs','','')]:
                out[col+'_ps']=max((r for r in paths if r['design']==name and (not src or src==r['source']) and r['target'].startswith(dst)),key=lambda r:float(r['ps']))['ps']
            yield out
if __name__=='__main__':
    assert (here/'proof.log').read_bytes().count(b'SAT proof finished - no model found: SUCCESS!')==1
    results=list(table())
    w=csv.DictWriter(sys.stdout,list(results[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(results)
