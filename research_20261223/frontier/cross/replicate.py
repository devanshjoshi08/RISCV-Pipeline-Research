from corpus import paths
from pathlib import Path
import csv,hashlib,subprocess,sys
manifest={r['name']:r for r in csv.DictReader(open('../../inputs/spec26_prefix.csv'))}
subprocess.run(['./replay'],check=True)
for p,n in paths():
 assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest[n]['sha256']
 subprocess.run(['./replay',p,n,'1800000','300000',sys.argv[1] if len(sys.argv)>1 else '32','32'],check=True)
