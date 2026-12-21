"""Extract the simulator readout from a second scratch copy, for oracle comparison."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess as sp
import sys
from build import HERE,run_ys

patch=HERE.parent/'quant/patch.py'
assert sha256(patch.read_bytes()).hexdigest()=='40e28f6e52e683fa414ba0fa2137989fdc249e3f7c1ba745c054a42bde77fe47'
p=Path('patched/src/TagePredictor.sv')
p.parent.mkdir(parents=True,exist_ok=True)
shutil.copyfile('slice/src/TagePredictor.sv',p)
sp.run([sys.executable,'-B',patch,p.parents[1]],check=True)
s=p.read_text()
for port in ['IN_predHistory','IN_writeHistory']:
    expr=f'tc_project32({{tc_local ? ~{port}[3] : {port}[63],{port}[62:0]}})'
    assert s.count(expr)==1
start=s.index('function automatic logic [31:0] tc_project32')
end=s.index('endfunction',start)+len('endfunction')
Path('patch_miter.sv').write_text('''module patch_miter(input [63:0] x, input tc_quant, output bad);
'''+s[start:end]+'''
    `include "oracle.svh"
    wire [31:0] actual=tc_project32({~x[3],x[62:0]});
    assign bad=actual != (tc_quant ? oracle_quantized(x) : oracle_literal(x));
endmodule
''')
log=run_ys('patch',['read_verilog -sv patch_miter.sv','prep -top patch_miter -flatten','opt -full',
                   'check -assert','sat -verify -prove bad 0 -show-inputs'])
assert log.count('SAT proof finished - no model found: SUCCESS!')==1
