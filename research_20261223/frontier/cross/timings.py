from corpus import paths
import subprocess,sys,csv,hashlib
manifest={r['name']:r for r in csv.DictReader(open('../../inputs/spec26_prefix.csv'))}
subprocess.run(['./timed'],check=True)
for p,n in paths():
 assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest[n]['sha256']
 subprocess.run(['./timed',p,n,'1800000','300000',sys.argv[1],sys.argv[2]],check=True)
