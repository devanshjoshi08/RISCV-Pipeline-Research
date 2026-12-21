from pathlib import Path
import subprocess,sys
h=Path(__file__).resolve().parent
for patch in [h.parent/'loop/guard.py',h/'patch.py']:
    subprocess.run([sys.executable,'-B',patch,sys.argv[1]],check=True)
