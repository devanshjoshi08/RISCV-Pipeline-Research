from pathlib import Path
import sys,subprocess
subprocess.run([sys.executable,'-B',Path(__file__).with_name("longer.py"),sys.argv[1],"matched"],check=True)
