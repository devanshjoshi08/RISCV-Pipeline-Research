set src [file dirname [file normalize [info script]]]
set tech ../tech
read_lef $tech/NangateOpenCellLibrary.tech.lef
read_lef $tech/mod.lef
read_liberty $tech/cells.lib
read_verilog input.v
link_design slice
source $src/constraints.tcl
report_units
check_setup -verbose
report_cell_usage
report_design_area
initialize_floorplan -die_area {0 0 116 116} -core_area {5 5 111 111} -site FreePDK45_38x28_10R_NP_162NW_34O
source $tech/make_tracks.tcl
source $tech/setRC.tcl
source $tech/global_connect.tcl
global_connect
source $tech/grid_strategy-M1-M4-M7.tcl
pdngen
set ::env(MIN_ROUTING_LAYER) metal2
set ::env(MIN_CLK_ROUTING_LAYER) metal4
set ::env(MAX_ROUTING_LAYER) metal10
source $tech/fastroute.tcl
source fixed.tcl
write_pin_placement pins.tcl
global_placement -density 0.52 -timing_driven -routability_driven
estimate_parasitics -placement
repair_design -cap_margin 25 -slew_margin 20
detailed_placement
check_placement -verbose
estimate_parasitics -placement
clock_tree_synthesis -buf_list {BUF_X4 BUF_X8 BUF_X16} -root_buf BUF_X16 -sink_clustering_enable
set_propagated_clock [all_clocks]
detailed_placement
estimate_parasitics -placement
repair_timing -setup -max_passes 4
repair_timing -hold -hold_margin 0.035 -allow_setup_violations
detailed_placement
check_placement -verbose
estimate_parasitics -placement
global_connect
write_db cts.odb
report_checks -digits 5
global_route -guide_file initial.guide -congestion_iterations 30 -verbose
estimate_parasitics -global_routing
write_db global.odb
write_verilog global.v
report_checks -digits 5
report_design_area
report_cell_usage
report_check_types -violators -max_capacitance -max_slew
