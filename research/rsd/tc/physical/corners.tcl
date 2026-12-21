# Common global-route geometry with each Liberty view.
set legacy 0
set stage fixed
define_corners cells fast slow
foreach corner {cells fast slow} {
    if {$corner eq "cells"} {read_liberty -corner $corner typical.lib} else {read_liberty -corner $corner $corner.lib}
}
read_db $design/$stage.odb
source constraints.tcl
source setRC.tcl
set_propagated_clock [all_clocks]
estimate_parasitics -global_routing
report_parasitic_annotation -report_unannotated
check_setup -verbose
puts "COVERAGE [llength [all_inputs -no_clock]] inputs [llength [all_outputs]] outputs [llength [all_registers]] registers [llength [all_clocks]] clocks"
report_cell_usage
source $design/groups.tcl
set ctrl [concat $direction_q $history_q]
proc compare {name args} {
    puts "PATH $name"
    foreach view {cells fast slow} {
        puts "CORNER $view"
        report_checks -corner $view {*}$args -digits 6 -fields {net slew capacitance} -format full_clock
    }
}
compare setup
compare hold -path_delay min
compare history -from $history_q -to $direction_q
compare feedback -from $ctrl -through [get_pins -of_objects [get_nets fetch_h*]] -to $ctrl
compare redirect -from $direction_q -through [get_pins -of_objects [get_nets fetch_pc*]] -to $ctrl
compare service -from [get_ports {update_pc* update_h* service taken}]
compare btb -from [get_ports {btb_hit* is_cond* update_en*}] -to $ctrl
compare restore -from $result -to $ctrl
compare checkpoint -from $history_q -to [concat $stall_h $packet]
compare dispatch -from $packet -to $iq
compare issue -from $iq -to $result
compare internal -from [all_registers] -to [all_registers]
compare boundary -from [all_inputs -no_clock]
puts END
foreach view {cells fast slow} {
    puts "RULES $view"
    report_check_types -corner $view -violators -max_capacitance -max_slew
}
