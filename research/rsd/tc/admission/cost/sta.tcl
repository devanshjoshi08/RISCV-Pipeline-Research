# Optional OpenSTA cross-check on one generated mapped netlist per process.
# Run with ARM=raw_exit sta -no_init -exit <path>/sta.tcl in scratch.
read_liberty cells.lib
read_verilog $::env(ARM).v
read_verilog harness.v
link_design harness
create_clock -name virtual -period 1
set_input_delay -clock virtual 0 [all_inputs]
set_input_transition 0.010 [all_inputs]
set_output_delay -clock virtual 0 [all_outputs]
set_load 4 [all_outputs]
check_setup -verbose
report_checks -path_delay max -digits 6 -fields {net slew capacitance}
report_check_types -violators -max_capacitance -max_slew
