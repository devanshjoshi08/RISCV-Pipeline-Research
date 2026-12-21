"""Recover six reference netlists. Add the static adjacent-window view to raw only."""
from pathlib import Path
import hashlib,sys,shutil,subprocess
HERE=Path(__file__).resolve().parent
QC=HERE.parent.parent/'second/quantcost'
sys.path.insert(0,str(QC))
import build,report
from slice import PINS

def main(src):
    patch=HERE.parent/'window/patch.py'
    assert hashlib.sha256(patch.read_bytes()).hexdigest()=='7de379afae1aa6fe3b5e02bc6c6df95773a383b5e2fe7e24e87f8733b26cd562'
    build.setup()
    build.extract(src)
    shutil.copytree('slice','patched')
    subprocess.run([sys.executable,'-B',patch,'patched'],check=True)
    text=Path('patched/src/TagePredictor.sv').read_text()
    logic=[]
    for i,w in enumerate([4,8,16]):
        for p in ['pred','write']:
            x='IN_'+p+'History'
            pred=f'({x}[{w-1}:0]=={x}[{2*w-1}:{w}])'
            original=f'''if (i=={i} && tc_window!=0) begin
            automatic logic both=(tc_window==1) ? {pred} : {x}[{w}];
            {p}Tags[i][8] ^= both;
            {p}Hashes[i][7] ^= both;
        end'''
            assert text.count(original)==1
            logic+=[f'    {p}Tags[{i}][8] ^= {pred};',f'    {p}Hashes[{i}][7] ^= {pred};']
    source=Path('cone.sv').read_text()
    start=source.rindex('end',0,source.index('for(genvar i=0;i<5;i=i+1) begin : key'))
    Path('window.sv').write_text(source[:start]+'\n'.join(logic)+'\n'+source[start:])
    build.JOBS.append('window')
    build.map_all()
    for f in ['cost.csv','paths.csv']:
        assert report.data(QC/f)==[r for r in report.data(f) if r['design']!='window']
    for arm,h in PINS.items():
        assert hashlib.sha256(Path(arm+'.json').read_bytes()).hexdigest()==h

if __name__=='__main__': main(Path(sys.argv[1]).resolve())
