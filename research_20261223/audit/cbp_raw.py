"""Check broad raw CBP traces, before all predictor simulations and scheduling."""
import argparse,csv,hashlib,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=HERE.parent/'scratch'/'traces'/'cbp')
    a=p.parse_args()
    with tempfile.TemporaryDirectory(dir=HERE) as out:
        exe=Path(out)/'raw'
        subprocess.run(['c++','-std=c++17','-O3',HERE/'cbp_raw.cpp','-o',exe,'-lz'],check=True)
        w=None
        for file in sorted(a.root.glob('*.gz')):
            meta={'trace':file.stem,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
            meta.update(dict(kv.split('=') for kv in subprocess.check_output([exe,file],text=True).split()))
            if not w:
                w=csv.DictWriter(sys.stdout,fieldnames=meta,lineterminator='\n');w.writeheader()
            w.writerow(meta);sys.stdout.flush()
            if int(meta['n'])!=2400000:raise RuntimeError(file)
if __name__=='__main__':main()
