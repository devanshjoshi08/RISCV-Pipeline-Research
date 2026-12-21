"""Score the post-confirmation addition under the guarded exit-only rule."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'quant'))
from analyze import pack,s,unpack,decode,correlate
from score_variants import setup,original,grid,modes
from csv import DictReader
def main(group,task):
    folder=here.parent/'blind'
    if group=='confirmation':
        s.inputs=list(DictReader((here.parent/'finalapps/manifest.csv').open()))
        s.programs=pack.programs=[r['program'] for r in s.inputs]
        s.cohort={p:group for p in s.programs}
    else:setup(group)
    extra=['literalE','quantizedE']
    if task=='pack':
        pack.archive(Path(sys.argv[3])/group,Path(sys.argv[4])/(group+'.tar.xz'),extra)
        return
    if group=='confirmation':
        rows=s.read(folder,'native',['native'])
        rows.update(s.read(folder,'sim',s.p12))
        list(grid(folder/'guard.tar.xz',modes,s.programs,rows,{}))
        live=folder/'qloop.tar.xz'
    else:
        rows=original(group)
        live=here.parent/'quant'/(group+'_guard.tar.xz')
    events=[]
    for arc,arms in [(live,['literalL','quantizedL']),(here/(group+'.tar.xz'),extra)]:
        for (p,m),buf in unpack(arc,s.programs,arms):
            rows[p,m]=correlate(rows[p,'native'][1],decode(buf,m,events,p))
    pairs=[(a,b) for a in extra for b in ['exit','exitJ','raw','both',a[:-1]+'L']]
    pairs.append(('quantizedE','literalE'))
    s.report(rows,extra,pairs,task,[group])
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
