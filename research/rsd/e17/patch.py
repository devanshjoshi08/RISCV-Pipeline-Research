"""Force one hybrid prediction source while retaining both training paths."""
from pathlib import Path
p=Path('FetchUnit/Gshare.sv')
s=p.read_text()
old='        return dirs[chooseGlobal[pc[10:2]][1]];'
assert s.count(old)==1
p.write_text(s.replace(old,'''        if (hybridMode==2) return dirs[0];
        if (hybridMode==3) return dirs[1];
        return dirs[chooseGlobal[pc[10:2]][1]];'''))
