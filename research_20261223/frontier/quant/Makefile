CXX ?= c++
CXXFLAGS ?= -std=c++20 -O3
all: layout trial stream joint direct
layout trial stream: %: %.cc awq.hh
	$(CXX) $(CXXFLAGS) $< -o $@
joint: joint.cc block.hh awq.hh
	$(CXX) $(CXXFLAGS) $< -o $@
direct: direct.cc folded.hh block.hh awq.hh
	$(CXX) $(CXXFLAGS) $< -o $@
export: export.cc direct.cc folded.hh block.hh awq.hh
	$(CXX) $(CXXFLAGS) $< -o $@
