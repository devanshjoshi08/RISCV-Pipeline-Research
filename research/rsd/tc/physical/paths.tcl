source $design/groups.tcl
proc pathcheck {name args} {
    puts "PATH $name"
    report_checks {*}$args -digits 6 -fields {net slew capacitance} -format full_clock
}
puts "REPORT $design $stage $corner"
puts "COVERAGE [llength [all_inputs -no_clock]] inputs [llength [all_outputs]] outputs [llength [all_registers]] registers [llength [all_clocks]] clocks"
check_setup -verbose
report_units
report_design_area
report_cell_usage
set ctrl [concat $direction_q $history_q]
pathcheck setup
pathcheck hold -path_delay min
pathcheck controller -from $ctrl -to $ctrl
pathcheck history -from $history_q -to $direction_q
pathcheck direction -from $direction_q -to $direction_q
pathcheck feedback -from $ctrl -through [get_pins -of_objects [get_nets fetch_h*]] -to $ctrl
pathcheck register -from $ctrl -to $history_q
pathcheck service -from [get_ports {update_pc* update_h* service taken}]
pathcheck btb -from [get_ports {btb_hit* is_cond* update_en*}] -to $ctrl
pathcheck reset -from [get_ports {rst reset_index*}]
if {$legacy} {
    pathcheck pc -from [get_ports fetch_pc*] -to $ctrl
    pathcheck recovery -from [get_ports {saved_h* valid* miss* repair_cond* exec_taken*}] -to $ctrl
} else {
    pathcheck pc -from [get_ports {pc_out* rw_pc* rename_pc* btb0* btb1* redirect*}] -to $ctrl
    pathcheck redirect -from $direction_q -through [get_pins -of_objects [get_nets fetch_pc*]] -to $ctrl
    pathcheck recovery -from [get_ports {valid* miss* repair_cond* exec_taken*}] -to $ctrl
    pathcheck restore -from $result -to $ctrl
    pathcheck checkpoint -from $history_q -to [concat $stall_h $packet]
    pathcheck dispatch -from $packet -to $iq
    pathcheck issue -from $iq -to $result
    pathcheck internal -from [all_registers] -to [all_registers]
    pathcheck boundary -from [all_inputs -no_clock]
}
puts "END"
report_tns -digits 6
report_check_types -violators -max_capacitance -max_slew
