CXX := clang++
BR := ../../branches
FLAGS := -std=c++20 -O3 -Deval_reference -fwrapv -I/opt/homebrew/include -I$(BR) -I../cross/.stage
LINK := -L/opt/homebrew/lib -llzma -lzstd -lz
route: route.cc ../cut/model.hh ../trace.hh ../cross/v2.hh $(BR)/refbp.h $(BR)/macro.h ../cross/.stage/ref.h
	$(CXX) $(FLAGS) $< $(LINK) -o $@
../cross/.stage/ref.h:
	cd ../cross && python3 prepare_ref.py
edges: edges.cc ../cut/model.hh ../trace.hh ../cross/v2.hh $(BR)/refbp.h $(BR)/macro.h ../cross/.stage/ref.h
	$(CXX) $(FLAGS) $< $(LINK) -o $@
