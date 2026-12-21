"""Build and run the two small single-thread checks in a disposable folder."""
from pathlib import Path
import os
import subprocess
import tempfile

here = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(dir=here) as tmp:
    for check in ('width','parity'):
        path = Path(tmp)/check
        subprocess.run([os.environ.get('CXX','c++'),'-std=c++17','-O2','-Wall','-Wextra',
                        '-Werror','-fsanitize=undefined','-fno-sanitize-recover=all',
                        here/(check+'.cpp'),'-o',path],env=dict(os.environ,TMPDIR=tmp),check=True)
        subprocess.run([path],check=True)
