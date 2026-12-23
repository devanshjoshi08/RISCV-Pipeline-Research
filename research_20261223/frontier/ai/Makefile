CXX := clang++
CXXFLAGS := -std=c++17 -O3 -Wall -Wextra -Werror
LDLIBS := -lz
%: %.cpp ai.hh
	$(CXX) $(CXXFLAGS) $< $(LDLIBS) -o $@
serial: rings.cpp
flow: rings.cpp
