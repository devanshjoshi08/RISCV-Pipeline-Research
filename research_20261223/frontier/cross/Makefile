CXX := clang++
ZSTD ?= /opt/homebrew/opt/zstd
CXXFLAGS := -std=c++17 -O3 -Wall -Wextra -Werror -I$(ZSTD)/include
LDLIBS := -L$(ZSTD)/lib -lzstd
check: check.cpp v2.hh
	$(CXX) $(CXXFLAGS) $< $(LDLIBS) -o $@
replay: replay.cpp v2.hh common.hh
	$(CXX) $(CXXFLAGS) $< $(LDLIBS) -o $@
timed: timed.cpp v2.hh timing.hh common.hh
	$(CXX) $(CXXFLAGS) $< $(LDLIBS) -o $@
BR := ../../branches
control: control.cc $(BR)/refbp.h $(BR)/macro.h $(BR)/branch_io.h .stage/ref.h
	$(CXX) -std=c++20 -O3 -Deval_reference -fwrapv -I/opt/homebrew/include -I$(BR) -I.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.stage/ref.h: prepare_ref.py
	python3 prepare_ref.py
