"""Save the isolated pilot and final comparisons. Supply scratch directory, output, suite name."""
import sys,tarfile,io,importlib.util
from pathlib import Path
from score import modes,here
spec=importlib.util.spec_from_file_location('core_archive',here.parent/'core/archive.py')
a=importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
z,dest,kind=sys.argv[1:]
if kind=='pilot':
    with tarfile.open(Path(dest)/'pilot.tar.xz','x:xz',preset=2) as ar:
        for v in ('v7','v8'):
            files=sorted((Path(z)/v).glob('test-*.log'))
            assert len(files)==9
            for f in files:
                body=f.read_bytes()
                assert body.count(b' done=1\n')==1
                t=tarfile.TarInfo(v+'_'+f.name)
                t.size=len(body)
                ar.addfile(t,io.BytesIO(body))
else:
    assert kind in ('trips','audit','guard')
    a.archive(Path(z)/kind,Path(dest)/(kind+'.tar.xz'),modes)
