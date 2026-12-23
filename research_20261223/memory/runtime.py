from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  entries=list(allinputs('--verify' in sys.argv))
  filters=[x for x in sys.argv[8:] if x!='--verify']
  if filters:entries=[e for e in entries if any(f in e.split('=')[0] for f in filters)]
  assert entries
  subprocess.run([str(path/'.build/v2banktime'),str(path/'data/skew.cross9.csv'),*sys.argv[1:8],*entries],check=True)
