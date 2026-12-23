from pathlib import Path
import sys,os,subprocess,hashlib,csv
D=Path(__file__).resolve().parent;R=D.parent;S=R/'scratch/verdict'
S.mkdir(exist_ok=True,parents=True);sys.path.insert(0,str(R/'branches'))
from ng_source import adjust,fresh
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def generate():
    (S/'seznec_cbp2025.h').write_text(adjust(fresh(),'wide'))
    subprocess.run([os.getenv('CXX','c++'),'-O3','-Wall','-Wno-unused-variable','-std=c++20','-fwrapv','-I'+str(S),D/'generate.cc','-lz','-o',S/'generate'],check=True)
    with (D/'input.csv').open('w')as f:
        print('name,n,errors,site,site_errors,old,data,conclusive,center,step,trace_sha,event_sha',file=f)
        for r in csv.DictReader((R/'inputs/cbp_windows.csv').open()):
            if r['group']!='fp' or r['member']!='1':continue
            src=R/'scratch/traces/cbp'/r['path'];assert sha(src)==r['gzip_sha256']
            out=S/(src.stem+'.bin');log=S/(src.stem+'.log')
            with log.open('w')as l:
                s=subprocess.check_output([S/'generate',src,out],text=True,stderr=l).strip()
            assert len(s.split(','))==9
            print(src.stem,s,sha(src),sha(out),sep=',',file=f,flush=True)
if __name__=='__main__':generate()
