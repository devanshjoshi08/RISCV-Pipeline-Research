"""Reconstruct extended keys and compare real and immediate-service outcomes."""
import sys,subprocess,io,csv,tempfile,tarfile
from pathlib import Path
h=Path(__file__).resolve().parent
sys.path.insert(0,str(h.parent))
from probe.score import report
from measure import configure,pack,unpack,s,choices
def main(out):
    configure('long')
    controls={(p,m):raw for (p,m),raw in unpack(h.parent/'window/long.tar.xz',s.programs,choices('window','long')) if m in ['exit','repeat']}
    columns='width updates matching regular provider active overridden errors active_errors'.split()
    columns.extend(m+'_'+f for m in ['raw','repeat','older'] for f in ('keys','minority','start0','start1','start2','start3'))
    rows=[]
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/'count'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror',h/'count.cc','-o',exe],check=True)
        for (p,m),raw in unpack(h/'served.tar.xz',s.programs,['exit','repeat']):
            job=subprocess.run([exe,str(int(m=='repeat'))],input=raw,capture_output=True)
            assert job.returncode==0,(p,m,job.stderr[-500:])
            assert job.stderr==controls.pop((p,m))
            widths=[]
            for values in csv.reader(io.StringIO(job.stdout.decode())):
                assert len(values)==len(columns)
                row=dict(zip(columns,map(int,values)))
                widths.append(row['width'])
                rows.append(dict(program=p,mode=m,**row))
            assert widths==[4,8,16]
    assert not controls
    report(rows,out,'programs.csv',h)
    totals=[]
    for m in ['exit','repeat']:
        for w in [4,8,16]:
            subset=[r for r in rows if r['mode']==m and r['width']==w]
            assert len(subset)==6
            totals.append(dict(mode=m,width=w,**{k:sum(r[k] for r in subset) for k in columns if k!='width'}))
    report(totals,out,'summary.csv',h)
    print('12 replays, every short key and all original votes checked')
if __name__=='__main__':
    if sys.argv[1:2]==['pack']:
        configure('long')
        pack.archive(Path(sys.argv[2]),Path(sys.argv[3]),['exit','repeat'])
    else:main(h if sys.argv[1:]==['--write'] else None)
