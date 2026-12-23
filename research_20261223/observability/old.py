"""Use the older single-index-fold references as controls."""
from pathlib import Path
import os,subprocess,hashlib
D=Path(__file__).resolve().parent;S=D.parent/'scratch/observability';S.mkdir(exist_ok=True,parents=True)
base=Path(os.getenv('CBP_SRC','/tmp/rsd-e18/cbp'))
for name,digest in [('64','38d6ac9cfac2483a83275f2fb295ad7b7a9f2d0efc3bcf787ecb0bf904037da6'),('192','2b707f06356878d8946e67a8e5775265e19cd8e131a32c1a604ca19860e3ef87')]:
    source=base/('cbp2016_tage_sc_l'+('_192kb'if name=='192'else '')+'.h')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
    s=source.read_text()
    x='(PC >> (abs (logg[bank] - bank) + 1))'
    assert s.count(x)==1
    (S/'legacy.h').write_text(s.replace('#define PRINTSIZE','// #define PRINTSIZE').replace(x,'(PC >> ((abs (logg[bank] - bank) + 1) & 31))'))
    subprocess.run([os.getenv('CXX','c++'),'-O3','-fwrapv','-std=c++20','-I'+str(S),D/'old.cc','-o',S/'legacy'],check=True)
    with (D/('legacy'+name+'.csv')).open('w')as f:subprocess.run([S/'legacy'],check=True,stdout=f,stderr=subprocess.DEVNULL)
