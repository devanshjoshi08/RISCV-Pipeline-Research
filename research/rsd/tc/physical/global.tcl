set stage cts
set corner cells
source restore.tcl
global_route -guide_file $design/route.guide -congestion_iterations 30 -verbose
write_db $design/grt.odb
estimate_parasitics -global_routing
report_checks -digits 5
report_checks -path_delay min -digits 5
report_design_area
report_cell_usage
report_check_types -violators -max_capacitance -max_slew
