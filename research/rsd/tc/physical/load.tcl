read_lef NangateOpenCellLibrary.tech.lef
read_lef mod.lef
read_liberty cells.lib
read_verilog table_fixed.v
read_verilog $design.v
read_verilog glue.v
read_verilog top.v
link_design predictor
report_units
