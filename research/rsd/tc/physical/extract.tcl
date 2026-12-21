set stage drt
set corner cells
source restore.tcl
define_process_corner -ext_model_index 0 X
extract_parasitics -ext_model_file rcx_patterns.rules
write_spef $design/drt.spef
