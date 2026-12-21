from pathlib import Path
import sys,subprocess
if len(sys.argv)>2:
    subprocess.run([sys.executable,'-B',Path(__file__).with_name('patch.py'),sys.argv[1]],check=True)
p=Path(sys.argv[1])/'sim/study.cpp'
s=p.read_text()
assert s.count('cycles<10000000')==1
p.write_text(s.replace('cycles<10000000','cycles<30000000'))
