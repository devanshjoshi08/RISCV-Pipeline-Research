source load.tcl
source constraints.tcl
check_setup -verbose
report_design_area
report_cell_usage
report_checks -digits 5
initialize_floorplan -die_area {0 0 390 390} -core_area {5 5 385 385} -site FreePDK45_38x28_10R_NP_162NW_34O
source make_tracks.tcl
source setRC.tcl
source global_connect.tcl
global_connect
source grid_strategy-M1-M4-M7.tcl
pdngen
set ::env(MIN_ROUTING_LAYER) metal2
set ::env(MIN_CLK_ROUTING_LAYER) metal4
set ::env(MAX_ROUTING_LAYER) metal10
source fastroute.tcl
place_pins -hor_layers metal5 -ver_layers metal6 -random -random_seed 314 -write_pin_placement $design/pins.tcl
global_placement -density 0.55 -timing_driven -routability_driven
estimate_parasitics -placement
repair_design -cap_margin 10 -slew_margin 10
detailed_placement
check_placement -verbose
write_db $design/placed.odb
estimate_parasitics -placement
report_checks -digits 5
report_design_area
clock_tree_synthesis -buf_list {BUF_X4 BUF_X8 BUF_X16} -root_buf BUF_X16 -sink_clustering_enable
set_propagated_clock [all_clocks]
detailed_placement
estimate_parasitics -placement
repair_timing -setup -max_passes 4
repair_timing -hold -allow_setup_violations
detailed_placement
check_placement -verbose
estimate_parasitics -placement
global_connect
write_db $design/cts.odb
report_checks -digits 5
