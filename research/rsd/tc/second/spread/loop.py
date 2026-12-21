from pathlib import Path
import subprocess,sys
subprocess.run([sys.executable,'-B',Path(__file__).with_name('patch.py'),sys.argv[1],'guard'],check=True)
