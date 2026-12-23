CXX ?= c++
CXXFLAGS ?= -std=c++20 -O3 -ffp-contract=off
forward screen: %: %.cc proj.hh
	$(CXX) $(CXXFLAGS) $< -framework Accelerate -o $@
