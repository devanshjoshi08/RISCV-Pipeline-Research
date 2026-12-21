set stage fixed
set corner cells
source restore.tcl
detailed_route -output_drc $design/violations.rpt -droute_end_iter 32 -verbose 1
write_db $design/drt.odb
write_verilog $design/final.v
write_def $design/final.def
