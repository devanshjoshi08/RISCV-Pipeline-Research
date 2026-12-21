read_liberty $corner.lib
read_db $design/$stage.odb
source constraints.tcl
source setRC.tcl
set ::env(MIN_ROUTING_LAYER) metal2
set ::env(MIN_CLK_ROUTING_LAYER) metal4
set ::env(MAX_ROUTING_LAYER) metal10
source fastroute.tcl
set_propagated_clock [all_clocks]
