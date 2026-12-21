from pathlib import Path
import csv,sys,re,io,tarfile,subprocess,tempfile
from collections import Counter
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent/'load'))
from score import sources,manifest,audit,reference,report
def scan(dirs):
    with tempfile.TemporaryDirectory() as work,tarfile.open(d.parent/'load/captures.tar.xz') as t:
        exe=Path(work)/'model'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror',d/'measure.cc','-o',exe],check=True)
        import hashlib
        for ix,g in enumerate(sources):
            ref=reference(g)
            for meta in manifest(g):
                p=meta['program']
                _,miss=audit(t.extractfile(p+'.log').read(),ref.pop(p),g,meta)
                mfile=Path(work)/'indices'
                mfile.write_text(''.join('%u %u\n'%z[:2] for z in miss))
                tr=(dirs[ix]/(p+'.trace')).read_bytes()
                assert hashlib.sha256(tr).hexdigest()==meta['trace_sha256']
                ret=subprocess.run([exe,mfile],input=tr,capture_output=True)
                assert ret.returncode==0,(p,ret.stderr)
                for line in csv.reader(io.StringIO(ret.stdout.decode())):
                    idx,*rest=map(int,line)
                    assert len(rest)==len(fields)
                    yield dict(group=g,program=p,mode=modes[idx],**dict(zip(fields,rest)))
modes=['all32','compared32','miss32','all128','compared128','miss128','recent15']
fields='instructions loads conditional errors direct early early_errors write dropped pending hits covers cross cross_misses rom rom_misses ram_misses'.split()
def main(argv):
    write=argv[:1]==['--write']
    dirs=list(map(Path,argv[int(write):]))
    if dirs:
        assert len(dirs)==4
        rows=list(scan(dirs))
    else:
        assert not write
        rows=[{k:(v if k in ('program','group','mode') else int(v)) for k,v in r.items()} for r in csv.DictReader((d/'images.csv').open())]
    ref={r['program']:r for r in csv.DictReader((d.parent/'load/programs.csv').open()) if r['mode']=='full'}
    mapped={(r['program'],r['mode']):r for r in rows}
    assert len(ref)==68 and len(mapped)==len(rows)==476
    out=[]
    for row in rows:
        meta=ref[row['program']]
        for k in ('instructions','conditional','errors'):assert row[k]==int(meta[k])
        assert row['direct']==int(meta['eligible']) and row['early']==int(meta['other_before'])
        assert row['early_errors']==int(meta['eligible_errors'])-int(meta['other_later_errors'])
        assert 0<=row['cross_misses']<=row['covers']<=min(row['early_errors'],row['hits'])
        assert row['covers']==row['ram_misses']+row['rom_misses']
        m=row['mode'];amnt=row['write']+row['dropped']+row['pending']
        assert amnt==(row['loads'] if m.startswith('all') else row['direct'] if m.startswith('compared') else int(meta['eligible_errors']) if m.startswith('miss') else 0)
    for m in modes:
        for omit in ('none','smaz'):
            samples=[r for r in rows if r['mode']==m and r['program']!=omit]
            totals={k:sum(r[k] for r in samples) for k in fields}
            out.append(dict(mode=m,omit=omit,**totals))
    for policy in ('compared','miss'):
        wins=sum(all(mapped[p,policy+k]['covers']>mapped[p,'all'+k]['covers'] for k in ('32','128')) for p in ref)
        print(policy,'wins at both sizes',wins)
    report(rows,d if write else None,'images.csv',d)
    report(out,d if write else None,'summary.csv',d)
if __name__=='__main__':main(sys.argv[1:])
