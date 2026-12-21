import sys,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
for script in [here.parent/'loop/guard.py',here/'patch.py']:
    subprocess.run([sys.executable,'-B',script,sys.argv[1]],check=True)
