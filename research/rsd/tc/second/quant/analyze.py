"""Read all variants against previously archived controls. Report equal weight per workload."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'rotate'))
from score_variants import setup,original,pack,s,grid,loop
from score import unpack,parse,correlate
modes=['literal','quantized']
arms=modes+[m+'L' for m in modes]
def decode(text,m,events=None,program=None):
    tag=b'QUANT 1\n' if m.startswith('quantized') else b'QUANT 0\n'
    header=b'TC_HISTORY W=64 K=56 P=12 enabled=0\nTC_LOCAL cap=63 enabled=1\nTC_SHORT W=32 K=24 P=12 enabled=1\n'
    if m.endswith(('L','E')):
        rule=2 if m.endswith('L') else 1
        assert text.startswith(f'TRIP {rule}\n'.encode()+header+tag)
        new=text.replace(header+tag,header).replace(b'AUDIT FIFO\n',b'')
        clean,good,bad=parse(new,'both' if rule==2 else 'exit',projection=True)
        if events is not None:
            assert program is not None
            events.append(dict(program=program,mode=m,corrected=good,introduced=bad,cover='',duff='',gsm='',
                               drops=text.count(b'AUDIT FIFO\n')))
        return clean
    assert text.startswith(header+tag)
    return text[len(header+tag):]
def inputs(name):
    setup(name)
    if name!='data':return original(name)
    folder=here.parent/'perturb'
    rows=s.read(folder,'grid',['raw','joint'])
    for p in s.programs:rows[p,'native']=rows[p,'raw']
    list(grid(folder/'guard.tar.xz',loop,s.programs,rows,{}))
    return rows
def main(name,task):
    setup(name)
    if task=='pack':
        source,dest=map(Path,sys.argv[3:])
        for k,ms in [('grid',arms[:2]),('guard',arms[2:])]:
            tag=name+'_'+k
            pack.archive(source/tag,dest/(tag+'.tar.xz'),ms)
        return
    rows=inputs(name)
    for k,ms in [('grid',arms[:2]),('guard',arms[2:])]:
        for (p,m),buf in unpack(here/(name+'_'+k+'.tar.xz'),s.programs,ms):
            rows[p,m]=correlate(rows[p,'native'][1],decode(buf,m))
    pairs=[(m,b) for m in modes for b in ['raw','joint']+([] if name=='data' else ['projection'])]
    pairs += [(m+'L',b) for m in modes for b in ['both','bothJ']]
    pairs += [('quantized','literal'),('quantizedL','literalL')]
    if name!='data':pairs += [(m,'both') for m in modes]
    if name=='data':
        for k,ms in [('grid',arms[:2]),('guard',arms[2:])]:
            from tarfile import open as tar
            with tar(here/('new9_'+k+'.tar.xz'),'r:xz') as ar:
                for m in ms:
                    assert decode(ar.extractfile('cobs_'+m+'.log').read(),m)==rows['cobs_control',m][1]
    s.report(rows,arms,pairs,task,['perm','redistribute','text'] if name=='data' else [name])
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
