# Dependent-load bypass

Run `python3 -B chain.py > repeat.csv` and `python3 -B chain_score.py repeat.csv`. Demand latency modeling and the register graph limitations follow `CHAIN_PROTOCOL.md`. [Apple's pointer-chasing patent](https://patents.google.com/patent/US20140337581A1/en) describes one-cycle early issue for a younger load on an older hitting load. The stronger control here extends the modeled register bypass to all load address inputs.

| Mode | Action | Measured schedule cycles |
| --- | --- | ---: |
| 0 | Reproduce original graph, checked at each instruction | 9,917,121 |
| 1 | Split writeback, exact RAW overlap | 9,608,056 |
| 2 | One-cycle hit bypass to dependent base | 9,566,889 |
| 3 | Same for any source of a load | 9,559,529 |
| 4 | Add one identity or immediate transformation | 9,524,085 |
| 5 | Also masks and shifts | 9,515,613 |
| 6 | Also shifted register additions | 9,494,753 |
| 7 | All single GPR-result transformations with loaded input | 9,480,296 |
| 8 | Also independent of loaded input | 9,443,807 |
| 9 | As in 7 plus early-hit bypass on transformation inputs | 9,436,356 |
| 10 | As in 6 plus early-hit bypass on transformation inputs | 9,453,055 |
| 11 | As in 4 plus early-hit bypass on transformation inputs | 9,503,318 |

Only 278 of 979,458 eligible dynamic ALU-to-load edges fit mask transformations. The best static expression oracle (mode 10) saves 106,474 cycles beyond mode 3. Identity and immediate folding plus the early hit control already account for 56,211. Most remaining opportunity comes from two integer and one FP sample. Static fits use expressions matching all observed inputs other than unavailable initial values and require at least four visits with variation. Dynamic equality does not prove opcode semantics. Issue ports, fusion timing, hardware tags, arithmetic complexity and move elimination are omitted. Freeze.
