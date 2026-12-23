CXX ?= c++
CBP ?= /tmp/rsd-e18/cbp
XZ ?= /opt/homebrew/opt/xz
CXXFLAGS = -std=c++20 -O3 -fwrapv -Wall -I$(CBP) -I$(XZ)/include
LINKFLAGS = -L$(XZ)/lib -llzma

census: census.cc champ.hh $(CBP)/cbp2016_tage_sc_l.h
	$(CXX) $(CXXFLAGS) census.cc $(LINKFLAGS) -o $@

paired: paired.cc champ.hh $(CBP)/cbp2016_tage_sc_l.h
	$(CXX) $(CXXFLAGS) paired.cc $(LINKFLAGS) -o $@

ZSTD ?= /opt/homebrew/opt/zstd
%26: %26.cc trace26.hh champ.hh
	$(CXX) $(CXXFLAGS) -I$(ZSTD)/include $< $(LINKFLAGS) -L$(ZSTD)/lib -lzstd -o $@

link26: link26.hh
critical26: link26.hh
addr26: link26.hh issue26.hh $(CBP)/cbp2016_tage_sc_l.h
offset26: link26.hh issue26.hh $(CBP)/cbp2016_tage_sc_l.h
vpn26: link26.hh issue26.hh $(CBP)/cbp2016_tage_sc_l.h
fill26: fill26.hh link26.hh issue26.hh $(CBP)/cbp2016_tage_sc_l.h
sector26: fill26.hh link26.hh issue26.hh $(CBP)/cbp2016_tage_sc_l.h
steer26: fill26.hh issue26.hh link26.hh $(CBP)/cbp2016_tage_sc_l.h
early26: fill26.hh issue26.hh link26.hh $(CBP)/cbp2016_tage_sc_l.h
hints26 early26: early26.hh fill26.hh issue26.hh link26.hh $(CBP)/cbp2016_tage_sc_l.h
distance26 hints26: hints26.hh early26.hh fill26.hh issue26.hh link26.hh $(CBP)/cbp2016_tage_sc_l.h
join26: early26.hh fill26.hh issue26.hh link26.hh $(CBP)/cbp2016_tage_sc_l.h
cluster26: early26.hh fill26.hh issue26.hh link26.hh $(CBP)/cbp2016_tage_sc_l.h
neighbor26: early26.hh fill26.hh issue26.hh link26.hh $(CBP)/cbp2016_tage_sc_l.h
graph/scaled: graph/scaled.cc champ.hh $(CBP)/cbp2016_tage_sc_l.h
	$(CXX) $(CXXFLAGS) $< $(LINKFLAGS) -lz -o $@
aliases/audit: aliases/audit.cc aliases/common.hh aliases/gpr.hh trace26.hh champ.hh
	$(CXX) $(CXXFLAGS) -I$(ZSTD)/include $< $(LINKFLAGS) -lz -L$(ZSTD)/lib -lzstd -o $@
aliases/timing: aliases/timing.cc aliases/common.hh aliases/gpr.hh trace26.hh champ.hh $(CBP)/cbp2016_tage_sc_l.h
	$(CXX) $(CXXFLAGS) -I$(ZSTD)/include $< $(LINKFLAGS) -lz -L$(ZSTD)/lib -lzstd -o $@
aliases/timing: aliases/profile.hh
aliases/choices: aliases/choices.cc aliases/profile.hh aliases/common.hh aliases/gpr.hh trace26.hh champ.hh $(CBP)/cbp2016_tage_sc_l.h
	$(CXX) $(CXXFLAGS) -I$(ZSTD)/include $< $(LINKFLAGS) -lz -L$(ZSTD)/lib -lzstd -o $@
merge/scan: merge/scan.cc aliases/profile.hh aliases/common.hh aliases/gpr.hh trace26.hh champ.hh $(CBP)/cbp2016_tage_sc_l.h
	$(CXX) $(CXXFLAGS) -I$(ZSTD)/include $< $(LINKFLAGS) -lz -L$(ZSTD)/lib -lzstd -o $@
merge/native: merge/native.cc
	$(CXX) -std=c++20 -O3 -mcpu=native -Wall $< -lz -o $@
merge/bounds: merge/scan.cc merge/engine.hh aliases/profile.hh aliases/common.hh aliases/gpr.hh trace26.hh champ.hh $(CBP)/cbp2016_tage_sc_l.h
	$(CXX) $(CXXFLAGS) -DPROBE -I$(ZSTD)/include $< $(LINKFLAGS) -lz -L$(ZSTD)/lib -lzstd -o $@
merge/member: merge/member.cc merge/native.cc
	$(CXX) -std=c++20 -O3 -mcpu=native -Wall $< -lz -o $@
absent/.stage/ref.h: ../frontier/cross/prepare_ref.py
	cd absent && python3 ../../frontier/cross/prepare_ref.py
absent/screen: absent/screen.cc absent/.stage/ref.h ../branches/refbp.h ../branches/macro.h ../frontier/trace.hh
	$(CXX) $(CXXFLAGS) -Deval_reference -Iabsent/.stage -I$(ZSTD)/include -Wno-sign-compare -Wno-unused-variable -Wno-unused-but-set-variable $< $(LINKFLAGS) -lz -L$(ZSTD)/lib -lzstd -o $@
absent/show: absent/show.cc ../frontier/trace.hh
	$(CXX) $(CXXFLAGS) $< -lz -o $@
absent/return: absent/return.cc ../frontier/trace.hh champ.hh
	$(CXX) $(CXXFLAGS) $< -lz -o $@
absent/live: absent/live.cc ../frontier/trace.hh champ.hh
	$(CXX) $(CXXFLAGS) $< -lz -o $@
absent/select: absent/select.cc absent/.stage/ref.h ../branches/refbp.h ../branches/macro.h ../frontier/trace.hh ../frontier/cut/model.hh
	$(CXX) $(CXXFLAGS) -Deval_reference -Iabsent/.stage -I../branches -I$(ZSTD)/include -Wno-sign-compare -Wno-unused-variable -Wno-unused-but-set-variable $< $(LINKFLAGS) -lz -L$(ZSTD)/lib -lzstd -o $@
versions/old: versions/old.cc ../frontier/cross/v2.hh
	$(CXX) $(CXXFLAGS) -I$(ZSTD)/include $< -L$(ZSTD)/lib -lzstd -o $@
multi/probe: multi/probe.cc ../frontier/trace.hh $(CBP)/lib/trace_reader.h
	$(CXX) $(CXXFLAGS) -DGZSTREAM_NAMESPACE=gz -I$(CBP)/lib -Wno-sign-compare $< $(CBP)/lib/gzstream.cc -lz -o $@
multi/permute: multi/permute.cc absent/.stage/ref.h ../branches/refbp.h ../branches/macro.h ../frontier/trace.hh
	$(CXX) $(CXXFLAGS) -Deval_reference -Iabsent/.stage -I$(ZSTD)/include -Wno-sign-compare -Wno-unused-variable -Wno-unused-but-set-variable $< $(LINKFLAGS) -lz -L$(ZSTD)/lib -lzstd -o $@
multi/hot: multi/hot.cc ../frontier/trace.hh
	$(CXX) $(CXXFLAGS) $< -lz -o $@
multi/semantic: multi/semantic.cc ../frontier/trace.hh
	$(CXX) $(CXXFLAGS) $< -lz -o $@
multi/satd: multi/satd.cc ../frontier/trace.hh
	$(CXX) $(CXXFLAGS) $< -lz -o $@
multi/.tmp/kernel: multi/kernel.cc multi/assemble.py multi/check_code.py
	mkdir -p multi/.tmp
	python3 -B multi/assemble.py
	clang -c multi/.tmp/kernel.S -o multi/.tmp/kernel.o
	$(CXX) $(CXXFLAGS) multi/kernel.cc multi/.tmp/kernel.o -lz -o $@
	python3 -B multi/check_code.py
