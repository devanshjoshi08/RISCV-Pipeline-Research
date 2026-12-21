# Enumerate one worst path per capture endpoint for each setup/hold view.
define_corners cells fast slow
foreach corner {cells fast slow} {
    if {$corner eq "cells"} {read_liberty -corner $corner typical.lib} else {read_liberty -corner $corner $corner.lib}
}
read_db $design/fixed.odb
source constraints.tcl
source setRC.tcl
set_propagated_clock [all_clocks]
estimate_parasitics -global_routing
foreach view {cells fast slow} {
    foreach delay {max min} {
        puts "ENDPOINTS $design $view $delay"
        report_checks -corner $view -path_delay $delay -group_count 10000 -endpoint_count 1 -format summary -no_line_splits -digits 6
        puts "END"
    }
}
