set src [file dirname [file normalize [info script]]]
set tech ../tech
set stage $::env(STAGE)
read_liberty $tech/$::env(CORNER).lib
read_db $stage.odb
source $src/constraints.tcl
set_propagated_clock [all_clocks]
if {$stage eq "global"} {
    source $tech/setRC.tcl
    estimate_parasitics -global_routing
} else {
    read_spef final.spef
}
report_units
report_parasitic_annotation -report_unannotated
puts "START_CHECK_SETUP"
check_setup -verbose
puts "COVERAGE [llength [all_inputs -no_clock]] [llength [all_outputs]] [llength [all_registers]] [llength [all_clocks]]"
foreach delay {min max} {
    puts "ENDPOINTS $delay"
    report_checks -path_delay $delay -group_path_count 2000 -endpoint_path_count 1 -format summary -digits 6
}
puts "END_ENDPOINTS"
proc group {label args} {
    puts "TIMING $label"
    report_checks {*}$args -fields {capacitance slew fanout net} -format full_clock -digits 6
}
set h [get_cells H_*]
set saved [get_cells Saved_*]
set tage [get_cells {A*_* B*_* Vote_*}]
set read32 [get_cells {R32_* B32_*}]
set read64 [get_cells {R64_* B64_*}]
set read [get_cells {R4_* R8_* R16_* R32_* R64_* B*_*}]
set train [get_cells {W4_* W8_* W16_* W32_* W64_*}]
set ctl [get_cells Ctl_*]
puts "GROUPS [llength $h] [llength $saved] [llength $tage] [llength $read32] [llength $read64] [llength $read] [llength $train] [llength $ctl]"
group setup
group hold -path_delay min
group internal -from [all_registers] -to [all_registers]
group history -from $h -to $read
group checkpoint -from $h -to [get_cells Capture_*]
group restored -from $saved -to $read
group controls -from $ctl -to $read
group direction -from $tage -through [get_pins select_64/Z] -to $h
group feedback -from $tage -through [get_pins select_64/Z] -to $read
group feedback32 -from $tage -through [get_pins select_64/Z] -to $read32
group feedback64 -from $tage -through [get_pins select_64/Z] -to $read64
group match32 -from [get_cells {A32_* B32_*}] -through [get_pins select_64/Z] -to $read
group match64 -from [get_cells {A64_* B64_*}] -through [get_pins select_64/Z] -to $read
group saved32 -from $saved -to $read32
group history32 -from $h -to $read32
foreach bank {4 8 16} {
    group read$bank -to [get_cells "R${bank}_* B${bank}_*"]
    group train$bank -to [get_cells "W${bank}_*"]
}
group read32 -to $read32
group read64 -to $read64
group tag32 -to [get_cells B32_*]
group index32 -to [get_cells R32_*]
group train32 -to [get_cells W32_*]
group train64 -to [get_cells W64_*]
group train -to $train
group update -to $h
group boundary -from [all_inputs -no_clock]
puts "END_TIMING"
report_check_types -violators -max_capacitance -max_slew -max_fanout -digits 6
puts "END_RULES"
