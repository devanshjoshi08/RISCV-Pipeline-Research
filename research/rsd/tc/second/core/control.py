"""Ablation. Raw 64-bit word and a 32-bit projection with no age past 63."""
from pathlib import Path
import sys
tp=Path(sys.argv[1])/'src/TagePredictor.sv'
s=tp.read_text()
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
change('logic tc_short_enabled;','logic tc_short_enabled,tc_local;')
change('tc_short_enabled = $test$plusargs("tc_short");','''tc_local = $test$plusargs("tc_local");
    if (tc_local && ($test$plusargs("tc_short") || $test$plusargs("tc_p12"))) $fatal("conflicting history controls");
    $display("TC_LOCAL cap=63 enabled=%0d", tc_local);
    tc_short_enabled = $test$plusargs("tc_short") || tc_local;''')
change("localparam logic tc_short_enabled = 1'b1;", "localparam logic tc_short_enabled = 1'b1,tc_local = 1'b0;")
for signal in ('IN_predHistory','IN_writeHistory'):
    change('tc_project32('+signal+')','tc_project32({tc_local ? ~'+signal+'[3] : '+signal+'[63],'+signal+'[62:0]})')
tp.write_text(s)
