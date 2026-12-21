"""Run one headless Docker route with a ten-minute progress record and 20-minute cap."""
import os
from pathlib import Path
import subprocess
import sys
import uuid

d = sys.argv[1]
assert d in {'raw_serial','phase_split','phase12'}
out = Path(d)
assert (out/'global.v').is_file() and (out/'fixed.odb').is_file()
tool=Path('local-openroad').read_text()
name='tc-physical-'+uuid.uuid4().hex
assert 'docker run --rm' in tool
wrapper=out/'route-openroad'
wrapper.write_text(tool.replace('docker run --rm',f'docker run --name {name} --rm'))
wrapper.chmod(0o700)
cmd=['bash', str(Path(__file__).resolve().with_name('flow.sh')),d,'route']
p=subprocess.Popen(cmd,env={**os.environ, 'OPENROAD':str(wrapper.resolve())})
try:
    p.wait(timeout=600)
except subprocess.TimeoutExpired:
    (out/'route.10min').write_bytes((out/'route.log').read_bytes())
    print(d,'10 minutes',*(out/'route.log').read_text().splitlines()[-3:],sep='\n',flush=True)
    try:
        p.wait(timeout=600)
    except subprocess.TimeoutExpired:
        subprocess.run(['docker','stop','--timeout','1',name],check=True)
        p.wait()
        (out/'route.timeout').write_text('Detailed route stopped at 1200 s. No extracted timing.\n')
        sys.exit(124)
sys.exit(p.returncode)
