import sys,subprocess,pathlib
from run import traces
from v2 import files
def allinputs(verify):
  for s in ['first','fresh','v2','phase2']:
    entries=traces([s],check=verify) if s in ['first','fresh'] else files('spec26_prefix.csv' if s=='v2' else 'spec26_phase2.csv',verify)
    for e in entries:yield s+':'+e
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  subprocess.run([str(path/'.build/v2skew'),'400000',sys.argv[1],*allinputs('--verify' in sys.argv)],check=True)
