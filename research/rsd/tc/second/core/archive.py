"""Pack exact stdout of all jobs. Identity events are retained."""
import csv,io,tarfile,sys
from pathlib import Path
here=Path(__file__).resolve().parent
programs=sorted(r['program'] for r in csv.DictReader((here.parent/'inputs/manifest.csv').open()))
def archive(inbox,out,modes,pattern="*.log"):
    expected=sorted(p+'_'+m+'.log' for p in programs for m in modes)
    assert sorted(f.name for f in inbox.glob(pattern))==expected
    with tarfile.open(out,'x:xz',preset=2) as tar:
        for name in expected:
            body=(inbox/name).read_bytes()
            assert body.count(b'OBS cycles=')==body.count(b' done=1\n')==1
            meta=tarfile.TarInfo(name)
            meta.size=len(body)
            tar.addfile(meta,io.BytesIO(body))
if __name__=='__main__':
    z=Path(sys.argv[1])
    dest=Path(sys.argv[2])
    if sys.argv[3:]==['fold']:
        archive(z/'fold',dest/'fold.tar.xz',('identity','stride','code','shuffled'))
    else:
        archive(z/'grid',dest/'sim.tar.xz',('raw','long','joint','projection'))
        archive(z/'anchors',dest/'native.tar.xz',('native',))
