from pathlib import Path
import hashlib,json,lzma,subprocess,sys,tempfile
d=Path(__file__).resolve().parent
def make(root):
    output={}
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'annotate'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror',d/'annotate.cc','-o',exe],check=True)
        for cohort in ('pilot','reserved'):
            data=json.loads(lzma.decompress((d.parent/cohort/'observations.json.xz').read_bytes()))
            for key,row in sorted(data.items()):
                p=root/cohort/key/'timing.bin'
                assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha']
                with p.open('rb') as stream:
                    output[key]=subprocess.check_output([exe],stdin=stream,text=True)
                print(key,flush=True)
    return output
if __name__=='__main__':
    x=make(Path(sys.argv[1]))
    p=d/'labels.json.xz'
    if '--emit' in sys.argv:p.write_bytes(lzma.compress(json.dumps(x,sort_keys=True).encode(),preset=3))
    else:assert json.loads(lzma.decompress(p.read_bytes()))==x
