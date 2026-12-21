ROOT := ../..
BUILD := .build/predictor_unit_tb

.PHONY: predictor_unit clean

predictor_unit:
	mkdir -p .build
	verilator --binary --assert --timing -Wall -Wno-fatal \
		--top-module predictor_unit_tb \
		--Mdir $(BUILD) \
		$(ROOT)/core/frontend/gshare_sgf.sv predictor_unit_tb.sv
	$(BUILD)/Vpredictor_unit_tb

clean:
	rm -rf .build
