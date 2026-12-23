from pathlib import Path
import csv,os,subprocess,sys,hashlib
root=Path(__file__).resolve().parents[1]
def build(stem):
    path=Path(os.getenv('CBP_SRC','/tmp/rsd-e18/cbp'))/'lib'
    if hashlib.sha256((path/'ittage.h').read_bytes()).hexdigest()!='21487b7f7ecbb283907bc7635fed1b51c81289459abb4458caad3a326ba96d64':raise ValueError(path)
    exe=root/'scratch/bin'/('indirect_'+stem)
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-I'+str(path),root/'indirect'/(stem+'.cc'),'-o',exe],check=True)
    return exe
def run(stem,sets):
    exe=build(stem)
    for ds in sets:
        outfile=root/'indirect'/(ds+'_'+stem+'.csv')
        with outfile.open('w') as f:
            subprocess.run([exe,'header','0','0'],check=True,stdout=f)
            for r in csv.DictReader((root/'frontend'/(ds+'_census.csv')).open()):
                raw=root/'scratch/edges'/ds/(r['name']+'.edge')
                assert hashlib.sha256(raw.read_bytes()).hexdigest()==r['edge_sha256']
                subprocess.run([exe,raw,r['name'],r['instructions']],check=True,stdout=f)
if __name__=='__main__':run('pilot',sys.argv[1:] or ['server','spec26','gtrace_v2'])
