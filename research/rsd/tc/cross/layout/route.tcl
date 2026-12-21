set src [file dirname [file normalize [info script]]]
set tech ../tech
read_liberty $tech/cells.lib
read_db global.odb
source $src/constraints.tcl
source $tech/setRC.tcl
set ::env(MIN_ROUTING_LAYER) metal2
set ::env(MIN_CLK_ROUTING_LAYER) metal4
set ::env(MAX_ROUTING_LAYER) metal10
source $tech/fastroute.tcl
set_propagated_clock [all_clocks]
detailed_route -output_drc drc.rpt -droute_end_iter 32 -verbose 1
write_db final.odb
write_verilog final.v
write_def final.def
check_placement -verbose
report_wire_length -detailed_route -summary
report_cell_usage
report_design_area
define_process_corner -ext_model_index 0 X
extract_parasitics -ext_model_file $tech/rcx_patterns.rules
write_spef final.spef
