"""Passive timestamping of short allocations and every serviced vote."""
from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent
root=Path(sys.argv[1])
subprocess.run([sys.executable,'-B',here.parent/'cross/route/patch.py',root],check=True)
def patch(module,before,after):
    p=root/'src'/(module+'.sv')
    src=p.read_text()
    assert src.count(before)==1,before
    p.write_text(src.replace(before,after))
patch('TagePredictor','i < NUM_STAGES; i=i+1) begin\n\n        TageTable','i < NUM_STAGES; i=i+1) begin: instrument\n\n        TageTable')
marker='// Branch Target Updates'
patch('BranchPredictor',marker,(here/'watch.svh').read_text()+'\n'+marker)
