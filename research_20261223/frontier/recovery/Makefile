CXX := clang++
BR := ../../branches
pressure: pressure.cc $(BR)/refbp.h $(BR)/macro.h ../cross/.stage/ref.h
	$(CXX) -std=c++20 -O3 -Deval_reference -fwrapv -I/opt/homebrew/include -I$(BR) -I../cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
../cross/.stage/ref.h:
	cd ../cross && python3 prepare_ref.py
