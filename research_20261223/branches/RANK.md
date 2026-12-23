# B26 PC-specific pressure control for int member 1

11:34 UTC. Frozen before this lane opens chunks 1 and 2, which are sequential extensions of the same workload. They are not independent applications. The target is conditional 0xfffff0d8f184. This is an adversarial program-specific control. Discovery used current member chunk 0, follower values and PC traces from the memory lane, including true rank sequences. It does not establish an automatic predictor.

For the prior f288 scan increment the rank index for every occurrence. Each f2cc identifies a nonempty slot. Insert that index after the head. A taken f2cc moves the inserted index to the head. At taken f280 mark that scan complete. Let c count subsequent f0a0 not taken and k count subsequent f490 occurrences. At the j-th zero-based f184 query, only if the prior head is c+1 and the index exists, predict rank roots[1+j−c−k] for j≥c+k. Fill earlier unknown ranks with 2…c,0 for the first c, zero for k insertions and then earlier reconstructed roots. Before predicting, replace each fallback rank with that visit’s f170 value if the older load has passed the specified lag. The table is predicted empty iff bit rank of the sum of 1<<rank over prior visits is zero.

Compare template alone, strict earlier-rank observations, and template + available older ranks in rank_branch.hh. Primary control is fill64. Also report 0,16,32,96,128,192,256. No current event rank in the forecast. Older control-flow outcomes are assumed available through the correctly reached prefix. A separate schedule check is needed for speculation. Baseline is native NG with wide GH, ordered 64-macro delay, drain on prediction miss, 400k warm and 2M measured per chunk. The passive correction does not alter predictor feedback or timing. Initial pilot fit 10,781/10,791 gated ranks and net +2,242 out of 4,216 f184 misses using fill64. No pointer state.

```sh
nice -n 10 python3 heap_profile.py
nice -n 10 python3 heap_trace.py int_1_0 int_1_1 int_1_2
```

Frozen input hashes for this control follow.
84a5b032b4243bb2f55324b644bbf495540f70f14158554628982dda85f311b6  rank_branch.hh
f715d9c8cbc8fb7cfd664b1d5f51ce387b5552e235ffd1177c6b1013b3171960  heap_trace.cc
370df7b90acdc32fb7026d93ff58e8d3b5fe9677645b35d4803348fe81fd61f6  heap_trace.py
819aafa0263c50d4d32c16e728acb543614a1108ddb05658808ed6b2011d11d4  ng_site.py

## Results and stronger branch-only controls

Reproduce after the commands above with `nice -n 10 python3 heap_belief.py && nice -n 10 python3 rank_carry.py`. These controls were added **after** viewing template outcomes on all three chunks. See heap_transfer.txt, heap_belief.csv, rank_carry.csv.

| int window | f184 errors | Gated rank correct/eligible | Net fill64 | Net template | Net one-state | Net four-state | Net sixteen-state |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1_0 | 4216 | 10781/10791 | 2242 | 415 | 1749 | 1914 | 1956 |
| 1_1 | 4345 | 10761/10765 | 2317 | 490 | 1830 | 2032 | 2068 |
| 1_2 | 3999 | 9088/9094 | 2059 | 104 | 1601 | 1795 | 1833 |

For each earlier visit, the number of f1d0 controls reached before the next f184 is the number of occupied levels traversed before insertion stops. This is a strong constraint on plausible prior ranks. Filter a weighted set of candidate cumulative masks by that exact count then add 1<<rank. Predict from the weighted bit value for the reconstructed current root. Priors favor the template for children, small ranks for inserted nodes, and assume exact ranks in the predicted remaining roots. After an inconsistency, abstain through the scan. The table uses a fixed 50% threshold, abstaining at ties. rank_carry.hh implements the one-state case directly from the branch path. It matches the Python labels in aggregate and reads no load records. The exploratory 8K × 7b indexed perceptron with positions, carry counts, ordering and crude template fields saves 1,156, 1,294, and 1,029 misses. It is a sensitivity model with many uncharged ports.

Independent scheduler application in ../memory/data/heap.branch.csv confirms the static order plus available older f170 values beats prior pointer traversal in int_1_0. The same appears in heap.branch2.csv. All are one specialized code path and site. No claim transfers to a different program. The observed gain is substantially exposed through control state, so a pointer tracker alone does not explain speedup.
