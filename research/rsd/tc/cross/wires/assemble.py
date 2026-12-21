"""Use the existing structural wrapper with identical flop, tag, input and pin boundaries."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'layout'))
from slice import generate,PINS
PINS['tag']='fc77f54319ad4189dd308f35ea1c47ea93b69926e227af215990ae7f7f4fc07e'
for arm in ('raw','tag'):
    generate(Path(sys.argv[1]),arm,int(sys.argv[2]))
assert Path('raw/fixed.tcl').read_bytes()==Path('tag/fixed.tcl').read_bytes()
