# Can an ordinary compressed frame occupy several copy engines?

This is a conditional architecture screen. All frames are valid, single-frame, dictionary-free Zstandard files produced locally by libzstd. They are unchanged during decode. [RFC8878](https://www.rfc-editor.org/rfc/rfc8878.html) specifies offset updates. [Rapidgzip](https://arxiv.org/abs/2308.08955) and [pugz](https://github.com/Piezoid/pugz) resolve dictionary references after parallel inflation with special marker bytes or extended marker storage. [ACEAPEX](https://arxiv.org/abs/2606.04268) changes encoding to allow more parallel LZ reconstruction. [Berkeley's hardware study](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2024/EECS-2024-236.pdf) explores history size and offload placement. [NVIDIA's proposed design](https://patents.google.com/patent/US20250200692A1/en) partitions entropy and sequence execution. None of this establishes novelty for the descriptor scheme below.

## Reproduce

Use Python 3.12+, a C++20 compiler and matching Homebrew libzstd 1.6.0. stage.py fetches the pinned zstd and Silesia archives by digest. The sample descriptions and levels are in pilot.sh. Raw data is capped at 8 MiB per file. The tokenizer and SPEC26 SQLite still use the shared research checkpoint paths. The latter is the raw trace prefix recompressed with the selected levels. Files in work/ are regenerable.

```
sh build.sh pilot
sh pilot.sh 3 > pilot.csv
sh pilot.sh 1 9 > sensitivity.csv
python3 -B summaries.py pilot.csv > overview.csv
sh build.sh format_test
work/format_test > format_test.csv
sh build.sh replay
sh replay.sh 3 > replay.csv
sh replay.sh 1 9 > stress.csv
sh build.sh packets
sh packets.sh 3 > packets.csv
```

The decoder hook records post-entropy literal count, match length, distance and repeat action, plus block boundaries. The compressor and decompressor round trip first. Census validates every emitted match against prior output, independently composes the three incoming slots symbolically and checks bound distances. Blocks may vary drastically in expanded size. At level 3 Mozilla has 576 nonfinal blocks below 128 KiB among 584 total. The schedule assumes output locations are available for direct accesses to the completed part of the frame. A complete design must recover lengths, buffer individual 128 KiB blocks, or delay those accesses, and must also supply prior entropy tables. No malformed frame support is claimed.

## Pending descriptors

Process K up to eight consecutive blocks totaling at most 1 MiB per stripe. All preceding stripes have already completed. Any concrete distance greater than 1 MiB is immediately resolvable because the source ends before this stripe. The first block has known offsets and only self or older data. Each later lane starts with private slot IDs for incoming repeat registers. Selecting an existing repeat slot only reorders private names. An explicit new value takes the slot of the last departing register. A decrement of the unknown first repeats that slot's value minus one into the last departing slot. Only three types of symbolic reads and six valid distinct source and destination decrement pairs are needed. In ordered replay, these symbolic operations act on the true initial values, while explicit values were already available at decode. An ending rename map supplies the next block's slots. If symbolic entries repair out of order, each must first be bound in order or the lane must maintain a separate symbolic chain.

Every pending match occupies at least three output bytes. The first 24 bits hold a value among 2^20 concrete distances and 12 symbolic codes, times a length and next-start flag with 15 possibilities. For a three-byte match in a 16-byte granule the next pending start there has gap 0 through 12 or is absent. Longer matches have one escape, a fourth byte encoding length and next-start gap, then three more bytes for lengths above 20. No marker overwrites literal bytes. A five-bit directory per 16 output bytes has value zero for an empty granule, 1 through 16 for its first start, or 1 if a prior pending match covers the initial bytes and no later start exists. In ordered replay a previous end beyond that initial byte disambiguates continuation-only marks. During first-pass classification this same directory conservatively marks source overlap. In each lane only one previous descriptor must be held until the next start or end of the block. Mode 0 defers all in-range later matches. Mode 1 uses this coarse directory, mode 2 checks exact source bytes as a comparator. Self repeats require only min(distance,length) prior source bytes. Materialization forwards overlapping output.

format_test checks 786,966 encoding and decoding cases plus 43,690 consecutive decrement operations. replay and stress reconstruct the original bytes in all 144 combinations of eight streams, three compression levels, two stripe widths and three modes. The ordinary symbolic chain assumes valid offsets. Concrete distances over 1 MiB on Dickens level 3 account for 14,546/999,823 matches including 20 short matches, so a real length solution matters.

## Cost limits

pilot estimates one local sequence per lane per tick, charging additional ticks per 16 literal or match bytes. All prior source-byte completion times are visible at no cost. A depth-D queue makes the i-th issue wait for the (i−D)-th completion. Concurrent ready matches may complete without bound. Thus the large-depth result is only a headroom proxy. replay models the unpipelined lane pass and ordered serial repair. It charges each deferred descriptor one issue plus whole extra 16-byte literal groups and each repair one tick per up to 16 match bytes. At level 3 and eight lanes with coarse readiness, overlapping the serial repair with later lanes gives only 1.04–1.75 times nominal serial, five of eight at most 1.2. No model yet charges arbitration, bank conflicts, marker traffic, entropy, length discovery, binding or off-chip service. No measured speedup follows.
