from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'spread'))
from score_keys import main
if __name__=='__main__':main(sys.argv[1],sys.argv[2],here)
