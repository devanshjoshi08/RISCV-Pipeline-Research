CXX ?= c++
CXXFLAGS = -std=c++20 -O3 -Wall -Wextra -Wno-sign-compare -I deps/unicorn/include
UC = deps/unicorn/lib/libunicorn.2.dylib -Wl,-rpath,$(CURDIR)/deps/unicorn/lib
all: build/smoke
build/smoke: smoke.cc trace.hh
	$(CXX) $(CXXFLAGS) $< $(UC) -o $@
build/replay: replay.cc trace.hh cache.hh
	$(CXX) $(CXXFLAGS) $< $(UC) -lz -o $@
build/dot_replay: dot_replay.cc trace.hh cache.hh
	$(CXX) $(CXXFLAGS) $< $(UC) -o $@
