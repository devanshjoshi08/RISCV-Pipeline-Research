from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'splitfill'))
import run
run.here=here
if __name__=='__main__':run.run(sys.argv[1],sys.argv[2:]or ['cbp','cbp_extra'])
