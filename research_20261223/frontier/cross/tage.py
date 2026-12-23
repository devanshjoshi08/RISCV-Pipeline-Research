from corpus import paths
import subprocess,sys,csv,hashlib,tempfile,os
from pathlib import Path
manifest={r['name']:r for r in csv.DictReader(open('../../inputs/spec26_prefix.csv'))}
subprocess.run(['./timed'],check=True)
with tempfile.TemporaryDirectory(dir='.') as folder:
 for p,n in paths():
  assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest[n]['sha256']
  labels=Path(folder)/(n+'.bin')
  subprocess.run(['./control',p,'1800000',labels],check=True,stdout=subprocess.DEVNULL)
  env=dict(os.environ,TAGE_LABELS=str(labels))
  if sys.argv[1]=='finite':env['FINITE_QUEUES']='1'
  subprocess.run(['./timed',p,n,'1800000','300000','2',sys.argv[2]],env=env,check=True)
  labels.unlink()
