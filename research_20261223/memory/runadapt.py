from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  subprocess.run([str(path/'.build/v2adapt'),'400000',sys.argv[1],*allinputs('--verify' in sys.argv)],check=True)
