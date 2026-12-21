create_clock -name core -period 3.20 [get_ports clk]
set_clock_transition 0.010 [get_clocks core]
set ins [all_inputs -no_clock]
set_input_delay -max 0.45 -clock core $ins
set_input_delay -min 0.25 -clock core $ins
set_output_delay -max 0.30 -clock core [all_outputs]
set_output_delay -min -0.05 -clock core [all_outputs]
set_clock_uncertainty -setup 0.08 [get_clocks core]
set_clock_uncertainty -hold 0.02 [get_clocks core]
set_driving_cell -lib_cell BUF_X1 -input_transition_rise 0.010 -input_transition_fall 0.010 $ins
set_load 4 [all_outputs]
