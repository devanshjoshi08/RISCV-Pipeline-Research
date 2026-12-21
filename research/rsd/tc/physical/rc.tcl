# Bracket wire uncertainty on the fixed nominal geometry. No claim of foundry corners.
set stage fixed
set corner cells
set legacy 0
source restore.tcl
source $design/groups.tcl
set ctrl [concat $direction_q $history_q]
set f [open setRC.tcl r]
set lines [split [read $f] "\n"]
close $f
proc point {name args} {
    puts "PATH $name"
    report_checks {*}$args -digits 6 -fields {net slew capacitance} -format full_clock
}
foreach factor {1.0 0.8 1.2} {
    puts "WIRE_SCALE $factor"
    set count 0
    foreach line $lines {
        if {[regexp {^set_layer_rc -layer (metal[0-9]+) -resistance ([^ ]+) -capacitance ([^ ]+)} $line _ layer r c]} {
            set_layer_rc -layer $layer -resistance [expr {$r*$factor}] -capacitance [expr {$c*$factor}]
            incr count
        }
    }
    if {$count != 10} {error "unexpected routing layer count"}
    set_wire_rc -signal -layer metal3
    set_wire_rc -clock -layer metal5
    estimate_parasitics -global_routing
    point setup
    point hold -path_delay min
    point internal -from [all_registers] -to [all_registers]
    point feedback -from $ctrl -through [get_pins -of_objects [get_nets fetch_h*]] -to $ctrl
    point restore -from $result -to $ctrl
    puts "END"
    report_check_types -violators -max_capacitance -max_slew
}
