set stage cts
set corner cells
source restore.tcl
# Explicitly realize constant inputs with one local tie per sink.
set block [ord::get_db_block]
source alias.tcl
set tied 0
foreach net [$block getNets] {
    if {[$net getSigType] in {POWER GROUND} && ![$net isSpecial]} {
        if {[llength [$net getBTerms]] || ![regexp {/(zero|one)_$} [$net getName]]} {
            error "unexpected supply net"
        }
        set value [expr {[$net getSigType] eq "POWER"}]
        set master [[ord::get_db] findMaster LOGIC${value}_X1]
        foreach it [$net getITerms] {
            incr tied
            set tie [odb::dbInst_create $block $master tie_$tied]
            $tie setLocation {*}[[$it getInst] getLocation]
            $tie setPlacementStatus PLACED
            set n [odb::dbNet_create $block tieterm_$tied]
            [$tie findITerm Z] connect $n
            puts "Tie [[$it getInst] getName]/[[$it getMTerm] getName] to $value"
            $it disconnect
            $it connect $n
        }
        if {[llength [$net getITerms]]} {error "connected supply"}
        puts "Remove empty constant [$net getName] (0 terminals)"
        odb::dbNet_destroy $net
    }
}
if {$tied != ($design eq "raw_serial" ? 0 : 6)} {error "unexpected tie count"}
buffer_ports -inputs -buffer_cell BUF_X4
detailed_placement
estimate_parasitics -placement
repair_design -max_wire_length 220 -cap_margin 20 -slew_margin 20
detailed_placement
check_placement -verbose
global_connect
global_route -guide_file $design/fixed.guide -congestion_iterations 30 -verbose
estimate_parasitics -global_routing
write_db $design/buffered.odb
report_check_types -violators -max_capacitance -max_slew
global_route -start_incremental
repair_design -cap_margin 12 -slew_margin 12
detailed_placement
check_placement -verbose
global_connect
global_route -end_incremental -congestion_iterations 30 -verbose
estimate_parasitics -global_routing -spef_file $design/fixed.spef
write_db $design/fixed.odb
write_verilog $design/global.v
report_checks -digits 5
report_checks -path_delay min -digits 5
report_design_area
report_cell_usage
report_check_types -violators -max_capacitance -max_slew
