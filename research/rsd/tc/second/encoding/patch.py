"""Run once on a disposable SoomRV tree. Only replace native history appends."""
from pathlib import Path
import sys
import re

here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
src=root/'src'
p=src/'BranchPredictor.sv'
rtl=p.read_text()
for name,value in [('BASE',4),('STAGES',6)]:
    assert re.search(r'^`define TAGE_'+name+r'\s+'+str(value)+r'\s*$',(src/'Config.sv').read_text(),re.M)
assert 'typedef logic[`TAGE_BASE*(1<<(`TAGE_STAGES-2))-1:0] BHist_t;' in (src/'Include.sv').read_text()
sites=[
 ('recHistory','bpFileRData.predTaken'),
 ('recHistory','recovery.histAct == HIST_WRITE_1'),
 ('recHistory','recovery.histAct == HIST_APPEND_1'),
 ('lookupHistory','OUT_predBr.taken'),
 ('updHistory','bpFileRData.predTaken')]
assert 'tc_step64' not in rtl
assert rtl.count('[$bits(BHist_t)-2:0]')==len(sites)
for var,y in sites:
    old=f'{var} = {{{var}[$bits(BHist_t)-2:0], {y}}};'
    assert rtl.count(old)==1,old
    rtl=rtl.replace(old,f'{var} = tc_step64({var}, {y}, tc_p12_enabled);')
where='// Mispredict Recovery'
assert rtl.count(where)==1
mode="""`ifdef VERILATOR
logic tc_p12_enabled;
initial begin
    tc_p12_enabled = $test$plusargs("tc_p12");
    $display("TC_HISTORY W=64 K=56 P=12 enabled=%0d", tc_p12_enabled);
end
`else
localparam logic tc_p12_enabled = 1'b1;
`endif
"""
rtl=rtl.replace(where,mode+(here/'append.svh').read_text()+'\n'+where)
assert rtl.count(' = tc_step64(')==5
p.write_text(rtl)
print('Installed W64 K56 P12 at all five appends. Verilator defaults to raw. Add +tc_p12 to enable.')
