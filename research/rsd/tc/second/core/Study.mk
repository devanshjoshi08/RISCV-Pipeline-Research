study:
	verilator --cc --exe --build --top-module Top --threads 1 --assert -sv -Ihardfloat \
	    --unroll-stmts 999999 -unroll-count 999999 -Wno-fatal -Wno-ENUMVALUE -Wno-GENUNNAMED \
	    -CFLAGS "-std=c++17" -j $(JOBS) sim/study.cpp $(SRC_FILES)
