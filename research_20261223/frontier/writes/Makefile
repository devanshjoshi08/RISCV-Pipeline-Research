CXX := clang++
CXXFLAGS := -std=c++20 -O3 -Wall -Wextra -Werror -I/opt/homebrew/include
census: census.cc ../cross/v2.hh
	$(CXX) $(CXXFLAGS) $< -L/opt/homebrew/lib -lzstd -o $@
reverse: reverse.cc ../cross/v2.hh
	$(CXX) $(CXXFLAGS) $< -L/opt/homebrew/lib -lzstd -o $@
BR := ../../branches
pressure: pressure.cc dyad.hh chronological.hh fragments.hh ../cut/model.hh ../trace.hh ../cross/v2.hh $(BR)/refbp.h $(BR)/macro.h ../cross/.stage/ref.h
	$(CXX) -std=c++20 -O3 -Deval_reference -fwrapv -I/opt/homebrew/include -I$(BR) -I../cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
../cross/.stage/ref.h:
	cd ../cross && python3 prepare_ref.py
mask: mask.cc dyad.hh
	$(CXX) $(CXXFLAGS) $< -o $@
fragments: fragments.cc fragments.hh dyad.hh
	$(CXX) $(CXXFLAGS) $< -o $@
sensitivity: sensitivity.cc pressure.cc dyad.hh chronological.hh fragments.hh ../cut/model.hh ../trace.hh ../cross/v2.hh $(BR)/refbp.h $(BR)/macro.h ../cross/.stage/ref.h
	$(CXX) -std=c++20 -O3 -Deval_reference -fwrapv -Wno-return-type -I/opt/homebrew/include -I$(BR) -I../cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
surface: surface.cc dyad.hh ../cross/v2.hh
	$(CXX) $(CXXFLAGS) $< -L/opt/homebrew/lib -lzstd -o $@
narrow: narrow.cc pressure.cc dyad.hh chronological.hh fragments.hh ../cut/model.hh ../trace.hh ../cross/v2.hh $(BR)/refbp.h $(BR)/macro.h ../cross/.stage/ref.h
	$(CXX) -std=c++20 -O3 -Deval_reference -fwrapv -Wno-return-type -I/opt/homebrew/include -I$(BR) -I../cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
