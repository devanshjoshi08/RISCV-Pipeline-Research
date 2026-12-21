read_liberty ../tech/cells.lib
read_db final.odb
puts "ROUTED [design_is_routed -verbose]"
check_placement -verbose
foreach rail {VDD VSS} {
    check_power_grid -net $rail
    puts "GRID_COMPLETE $rail"
}
