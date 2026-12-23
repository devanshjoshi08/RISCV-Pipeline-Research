CXX ?= c++
CXXFLAGS ?= -O3 -std=c++20 -Wall -Wextra -Wpedantic
all: .build/census
ZSTD_FLAGS ?= $(shell pkg-config --cflags --libs libzstd 2>/dev/null || echo -I/opt/homebrew/include -L/opt/homebrew/lib -lzstd)
.build/v2%: v2%.cpp v2reader.h cbp.h path_mdp.h folded.h cert.h qsample.h
	mkdir -p .build
	$(CXX) $(CXXFLAGS) $< -o $@ -lz $(ZSTD_FLAGS)
.build/%: %.cpp cbp.h path_mdp.h
	mkdir -p .build
	$(CXX) $(CXXFLAGS) $< -o $@ -lz
.build/rankcheck: rank.h
.build/v2ranks .build/v2tails: rankprog.h rank.h
.build/v2shared: rankprog.h rank.h
.build/v2adapt: bank.h
.build/v2banktime: bank.h
CUT_DEPS = cohort.hh ../frontier/cut/service.hh ../frontier/cut/couple.hh ../frontier/cut/model.hh ../frontier/trace.hh ../frontier/cross/v2.hh ../branches/refbp.h ../branches/macro.h ../frontier/cross/.stage/ref.h
.build/cohort: cohort.cpp $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/lead: lead.cpp $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/gate: gate.cpp $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/spatial: spatial.cpp $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/arrivals: arrivals.cpp $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/writecheck: writecheck.cpp $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/lead: energy.hh
.build/capacity: capacity.cpp $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/capacity: pressure.hh
.build/arbitrary: arbitrary.cpp pressure.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/helper: helper.cpp $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/writecheck: writemodel.hh
.build/helpermem: helpermem.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/cause: cause.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/witness: witness.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/cause .build/witness: cause.hh
.build/affine: affine.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/affine .build/witness: cause.hh witness.hh
.build/split: split.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/roles: roles.cpp roles.hh ../frontier/cross/v2.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -I/opt/homebrew/include $< -L/opt/homebrew/lib -lzstd -o $@
.build/hazard: hazard.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/hazard: roles.hh
.build/roleproof: roleproof.cpp roleproof.hh roles.hh ../frontier/cross/v2.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -I/opt/homebrew/include $< -L/opt/homebrew/lib -lzstd -o $@
.build/proofarm: proofarm.cpp ../frontier/trace.hh roleproof.hh roles.hh ../frontier/cross/v2.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -I/opt/homebrew/include $< -L/opt/homebrew/lib -lzstd -lz -o $@
.build/armcheck: armcheck.cpp ../frontier/trace.hh roleproof.hh roles.hh ../frontier/cross/v2.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -I/opt/homebrew/include $< -L/opt/homebrew/lib -lzstd -lz -o $@
.build/proofhazard: proofhazard.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/hazard .build/proofhazard: hazard.hh roles.hh
.build/proofhazard: roleproof.hh
.build/propagate: propagate.cpp propagate.hh roleproof.hh roles.hh ../frontier/cross/v2.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -I/opt/homebrew/include $< -L/opt/homebrew/lib -lzstd -o $@
.build/stackdiag: stackdiag.cpp propagate.hh roleproof.hh roles.hh ../frontier/cross/v2.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -I/opt/homebrew/include $< -L/opt/homebrew/lib -lzstd -o $@
.build/xvalidate: xvalidate.cpp propagate.hh roleproof.hh roles.hh ../frontier/cross/v2.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -I/opt/homebrew/include $< -L/opt/homebrew/lib -lzstd -o $@
.build/xedge: xedge.cpp byteorder.hh propagate.hh roleproof.hh roles.hh ../frontier/cross/v2.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -I/opt/homebrew/include $< -L/opt/homebrew/lib -lzstd -o $@
.build/order: order.cpp byteorder.hh propagate.hh roleproof.hh roles.hh ../frontier/cross/v2.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -I/opt/homebrew/include $< -L/opt/homebrew/lib -lzstd -o $@
.build/mdpcover: mdpcover.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/mdpcover: hazard.hh roles.hh roleproof.hh byteorder.hh propagate.hh path_mdp.h cbp.h
.build/xcover: xcover.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/xcover .build/mdpcover: mdpcover.hh hazard.hh roles.hh roleproof.hh byteorder.hh propagate.hh path_mdp.h cbp.h
.build/release: release.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/release: mdpcover.hh hazard.hh roles.hh roleproof.hh byteorder.hh propagate.hh path_mdp.h cbp.h
.build/budget: budget.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/budget: mdpcover.hh hazard.hh roles.hh roleproof.hh byteorder.hh propagate.hh path_mdp.h cbp.h
.build/fuse: fuse.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/fuse: fuse.hh roleproof.hh roles.hh propagate.hh
.build/xfuse: xfuse.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/xfuse: fuse.hh roleproof.hh roles.hh propagate.hh
.build/restrict: restrict.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/restrict: restrict.hh fuse.hh roleproof.hh roles.hh propagate.hh byteorder.hh
.build/xrestrict: xrestrict.cpp writemodel.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/xrestrict: restrict.hh fuse.hh roleproof.hh roles.hh propagate.hh byteorder.hh
.build/window: sub/window.cpp sub/common.hh ../interactions/aliases/common.hh ../frontier/trace.hh
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -fwrapv -I/opt/homebrew/include $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
.build/subsim: sub/sim.cpp sub/sim.hh sub/program.hh sub/common.hh $(CUT_DEPS)
	mkdir -p .build
	$(CXX) -O3 -std=c++20 -Deval_reference -fwrapv -I/opt/homebrew/include -I../branches -I../frontier/cross/.stage $< -L/opt/homebrew/lib -llzma -lzstd -lz -o $@
