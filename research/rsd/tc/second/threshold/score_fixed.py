"""Constant remap versus counting and raw under all three backends."""
from pathlib import Path
from csv import DictReader
import sys
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root/'quant'))
from analyze import s,pack,setup,original,grid,decode,unpack,correlate
from score import modes

def main(group,task):
    fresh=group=='confirmation'
    folder=root/'blind'
    if fresh:
        s.inputs=list(DictReader((root/'finalapps/manifest.csv').open()))
        s.programs=pack.programs=[r['program'] for r in s.inputs]
        assert len(s.programs)==len(set(s.programs))==8
        s.cohort={p:group for p in s.programs}
    else:setup(group)
    choices=[('grid',['fixed']),('guard',['fixedE','fixedL'])]
    if task=='pack':
        source,dest=map(Path,sys.argv[3:])
        for kind,arms in choices:
            tag=group+'_'+kind
            pack.archive(source/tag,dest/(tag+'.tar.xz'),arms)
        return
    if fresh:
        rows=s.read(folder,'native',['native'])
        rows.update(s.read(folder,'sim',s.p12))
        list(grid(folder/'guard.tar.xz',modes,s.programs,rows,{}))
        s.validate(rows)
    else:rows=original(group)
    for suffix,file in [('',folder/'q.tar.xz' if fresh else root/'quant'/(group+'_grid.tar.xz')),
                        ('L',folder/'qloop.tar.xz' if fresh else root/'quant'/(group+'_guard.tar.xz')),
                        ('E',root/'exits'/(group+'.tar.xz'))]:
        for (p,m),buf in unpack(file,s.programs,['literal'+suffix,'quantized'+suffix]):
            rows[p,m]=correlate(rows[p,'native'][1],decode(buf,m))
    for kind,arms in choices:
        for (p,m),buf in unpack(here/(group+'_'+kind+'.tar.xz'),s.programs,arms):
            tag=b'REMAP32 constant=60000000\n'
            assert buf.count(tag)==1 and b'QUANT ' not in buf and b'AUDIT FIFO' not in buf
            # Standard reader verifies the raw-state configuration and the loop rule.
            clean=decode(buf.replace(tag,b'QUANT 0\n'),m)
            rows[p,m]=correlate(rows[p,'native'][1],clean)
    pairs=[]
    for suffix,baseline in [('', 'raw'),('L','both'),('E','exit')]:
        fixed='fixed'+suffix
        pairs.extend([(fixed,baseline),('literal'+suffix,fixed),('quantized'+suffix,fixed)])
    s.report(rows,['fixed','fixedL','fixedE'],pairs,task,[group])
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
