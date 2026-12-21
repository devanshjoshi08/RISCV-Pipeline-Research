set legacy 1
set stage audit
set corner cells
read_lef NangateOpenCellLibrary.tech.lef
read_lef mod.lef
read_liberty cells.lib
read_verilog table_fixed.v
read_verilog $design.v
read_verilog audit.v
link_design predictor
create_clock -name core -period 3.20 [get_ports clk]
set_clock_transition 0.010 [get_clocks core]
set_input_delay -clock core 0 [all_inputs -no_clock]
set_input_transition 0.010 [all_inputs -no_clock]
set_output_delay -clock core 0 [all_outputs]
set_load 4 [all_outputs]
source paths.tcl
