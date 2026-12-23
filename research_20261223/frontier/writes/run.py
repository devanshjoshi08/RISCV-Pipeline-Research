import csv,hashlib,os,subprocess,sys
from pathlib import Path
home=Path(__file__).resolve().parents[2]
exe=os.getenv('EXE','./census')
subprocess.run([exe],check=True)
for suffix in sys.argv[1:] or ['prefix']:
 for row in csv.DictReader((home/'inputs'/('spec26_'+suffix+'.csv')).open()):
  p=home/'scratch/traces'/('spec26' if suffix=='prefix' else 'spec26_'+suffix)/row['path']
  assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
  subprocess.run([exe,p,row['name'],os.getenv('N','1800000'),os.getenv('WARM','300000')],check=True)
