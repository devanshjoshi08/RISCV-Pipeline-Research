set legacy 0
source restore.tcl
if {$stage eq "drt"} {
    read_spef $design/drt.spef
} elseif {$stage eq "fixed"} {
    estimate_parasitics -global_routing
} else {
    estimate_parasitics -placement
}
report_parasitic_annotation
source paths.tcl
