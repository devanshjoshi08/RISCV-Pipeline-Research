"""Apply the branches lane reference preparation privately; verify generated source."""
import os,hashlib
from pathlib import Path
src=Path(os.getenv('CBP_SRC','/tmp/rsd-e18/cbp'))/'cbp2016_tage_sc_l_192kb.h'
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(src.read_bytes())=='2b707f06356878d8946e67a8e5775265e19cd8e131a32c1a604ca19860e3ef87'
raw=src.read_text()
old='(PC >> (abs (logg[bank] - bank) + 1))'
assert raw.count(old)==1
out=raw.replace(old,'(PC >> ((abs (logg[bank] - bank) + 1) & 31))').replace('#define PRINTSIZE','// #define PRINTSIZE')
assert digest(out.encode())=='20aaaf40b3db03c9e9861c771afb171de09373bff444d0ec98c0dc1ff08ac588'
dst=Path('.stage/ref.h')
dst.parent.mkdir(exist_ok=True)
dst.write_text(out)
