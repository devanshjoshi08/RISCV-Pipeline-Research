# Tournament comparator

[Design](DESIGN.md) · [55 simulations](summary.csv) · [Matched comparisons](analysis.txt) · [Prior art and limitations](../literature/branch-alternatives.md)

The conventional hybrid uses one bit each from the address and global counter banks as saved fetch predictions. On a disagreement only, the selector learns which guessed correctly. Both banks continue training. A prediction at a BTB miss cannot by itself cause a taken fetch. Disagreement statistics count serviced branch results, including jumps, speculative execution and traffic without useful BTB hits. They do not count retired conditional mistakes. E12's separate retirement probe measures those.

On original layouts, the hybrid beat the tagged model on 8 of 11 programs but cost 0.689% more cycles by geometric mean. Each program gets equal weight. The hybrid lost 7.17% on ud and 5.34% on slre. Even dropping the worst single workload did not reverse the aggregate result. Both models improved on fixed ten-bit gshare. Neither comparison demonstrates a new algorithm. See E16 for relocation sensitivity.

All 44 rerun controls agree with E12 on shared fields. One served event can access multiple tables, with no extra simulated latency. The hybrid uses a smaller global table and a different index from standalone gshare, so this comparison cannot assign the gap to the chooser alone. The best-direct comparator chooses the fastest single table on each image after measurement. It is a headroom diagnostic, with no hardware for choosing in advance.
