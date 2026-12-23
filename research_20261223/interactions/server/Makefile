CXX ?= c++
CXXFLAGS = -std=c++20 -O3 -Wall -Wno-sign-compare
stlb: stlb.cc ../champ.hh
	$(CXX) $(CXXFLAGS) -I/opt/homebrew/opt/xz/include $< -lz -o $@
