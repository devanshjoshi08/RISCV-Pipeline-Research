"""Create an instrumented TAGE-only test from pinned sources in an empty directory."""
import hashlib
from pathlib import Path
import shutil,subprocess,sys
here=Path(__file__).resolve().parent
orig=Path(sys.argv[1]).resolve()/'src'
work=Path('patch/src')
work.mkdir(parents=True)
for name,digest in {
    'TagePredictor':'13acca87d670c5efa2b2deb2d116725b2a1904375326e3afe3d22901ce9fd607',
    'TageTable':'863435e85c907aa599f012f9824103cb38cb1a891d69bd81aa4766e99df5a16f',
    'BranchPredictionTable':'913e4a4784d76647c042639993698762269b06f8d8b9024d01b4fbdec66bbb17',
    'Config':'1bcafabb5508fcf1600c00611a700ef294ce85f721c1914fae0d76f26fb80e7b',
    'Include':'521fa7ffb8fe67cc0070bddd14d191f1edf201933a529359de57ace5c25016f6',
    'BranchPredictor':'9780695ab6ba3b67570b490f7843f69e8425cb5b6064479de4b11bfb8713659a',
}.items():
    source=orig/(name+'.sv')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==digest,name
    shutil.copyfile(source,work/source.name)
for f in ['../../second/encoding/patch.py','../../second/encoding/patch_short.py',
          '../../second/core/control.py','../window/patch.py']:
    subprocess.run([sys.executable,'-B',here/f,'patch'],check=True)
s=(work/'TagePredictor.sv').read_text()
anchor='\n    end\nend\n\nreg[7:0] random;'
logic=s[s.index('\n        if (i==0 && tc_window!=0) begin'):s.index(anchor)]
assert logic.count('tc_window!=0')==6 and logic.count(' ^= both;')==12
stock=(orig/'TagePredictor.sv').read_text()
# Same three procedural-local lifetime fixes as second/core/adapter.py.
for decl in ('integer hist_bits =','reg[NUM_STAGES-1:0] followingAllocAvail =','reg temp = 0'):
    assert stock.count(decl)==1
    stock=stock.replace(decl,'automatic '+decl)
assert hashlib.sha256(stock.encode()).hexdigest()=='f8051e90dbe8c3c16ab19045ddcc34bff295fa18c535adc6f5a6218c92998b20'
assert stock.count(anchor)==1 and stock.count('    input wire clk,')==1
variant=stock.replace('module TagePredictor','module WindowPredictor').replace(
    '    input wire clk,','    input wire [1:0] tc_window,\n    input wire clk,').replace(anchor,logic+anchor)
defs=[l for l in (orig/'Config.sv').read_text().splitlines()
      if l.startswith(('`define BP_BASEP_ID_LEN','`define TAGE_'))]
types=[l for l in (orig/'Include.sv').read_text().splitlines()
       if l.endswith((' BHist_t;', ' TageID_t;')) and l.startswith('typedef logic')]
assert len(defs)==6 and len(types)==2
Path('model.sv').write_text('\n'.join(defs+types+[(orig/(n+'.sv')).read_text()
    for n in ('BranchPredictionTable','TageTable')]+[stock,variant]))
Path('delta.sv').write_text(logic+'\n')
