"""Build one static tag-only view using the raw controller and both reconstructed histories."""
from pathlib import Path
import hashlib,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent.parent/'second/quantcost'))
import build

def main():
    build.setup()
    build.extract(Path(sys.argv[1]).resolve())
    text=Path('cone.sv').read_text()
    at=text.rindex('end',0,text.index('for(genvar i=0;i<5;i=i+1) begin : key'))
    logic=[]
    for i,w in enumerate((4,8,16)):
        for port in ('pred','write'):
            h='IN_'+port+'History'
            logic.append(f'    {port}Tags[{i}][8] ^= ({h}[{w-1}:0]=={h}[{2*w-1}:{w}]);')
    Path('tag.sv').write_text(text[:at]+'\n'.join(logic)+'\n'+text[at:])
    build.JOBS.append('tag')
    build.map_all()
    for f in ('cost.csv','paths.csv'):
        assert Path(f).read_text().startswith((build.HERE/f).read_text())
    for key in ['tag','raw']:
        print(key,hashlib.sha256(Path(key+'.json').read_bytes()).hexdigest())
if __name__=='__main__': main()
