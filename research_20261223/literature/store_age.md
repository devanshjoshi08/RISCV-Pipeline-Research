# Address-indexed store candidates and overflow age

2026-12-23. The closest prior schemes separate a small fast forwarding structure from checking. The candidate contribution would be a bounded **sound** representation of resolved stores that avoids a second check on the common path and eliminates per-bucket retirement and squash writes.

| Mechanism | Difference to test |
|---|---|
| [Gandhi et al., ISCA 2005, Loose Check Filter](https://pages.cs.wisc.edu/~isca2005/papers/07B-01.PDF) | Address-hashed 6-bit count plus latest Store Redo Log index, guaranteed absence at zero and single full address/age check at nonzero. Uses a specialized redo log and stalls on overflow. Test 1–3 pointers plus exact count or a saturating count. |
| [US20050010744](https://patents.justia.com/patent/20050010744) and [US20160232098, steps S205–235](https://patents.google.com/patent/US20160232098A1/en) | Indexed forwarding and an n-way cache with logical address index, age, byte validity, 8-byte pieces and youngest older selection. The latter explicitly checks against the full store queue after forwarding. |
| [Stone et al., MICRO 2005](https://citeseerx.ist.psu.edu/document?doi=de21b336b6b4ecf4975f388f6df2f0c0ab3be714&repid=rep1&type=pdf), [SQIP](https://acg.cis.upenn.edu/papers/micro05_storeq.pdf) and [NoSQ](https://acg.cis.upenn.edu/papers/micro06_NoSQ.pdf) | Address-indexed forwarding cache and age-indexed validation, or predicted SQ index / producer with selective reexecution. Compare the costs of speculation and recovery. |
| [Setthumadhavan et al., MICRO 2003, §3.1.1](https://www.cs.utexas.edu/~skeckler/pubs/micro03_lsq.pdf) | Counting filters, flash clears or freezing overflowing buckets. Size for false positives and finite bandwidth. |
| [Castro et al., JSA 2009, §§5–6](https://www.sciencedirect.com/science/article/abs/pii/S1383762108001409), [text](https://www.academia.edu/81721943/Using_age_registers_for_a_simple_load_store_queue_filtering), [follow-up](https://oa.upm.es/9393/1/INVE_MEM_2010_87640.pdf) | Banked oldest store ages, two-bit lap prefixes, searching on commit and age correction at ROB wrap. Follow-up cites update cost and uses a global oldest age plus Bloom. |
| [SVW, §3.3](https://acg.cis.upenn.edu/papers/jilp06_SVW.pdf) | Address-indexed store sequence summary filters reexecutions, drains pipeline and flash-clears on serial wrap. |

## Allow harmless stale candidates to return

[wrap_invariant.py](wrap_invariant.py) checks an abstract one-bucket invariant under insert, retire and arbitrary removal. Run with Python 3 in this directory. Store Y modulo M ≥ Q, where Q is queue capacity, plus two distinct backward distances 1…Q−1. Let y = ((Y − F − 1) mod M) + 1 at oldest-retired serial F. Treat y > Q as empty and keep only positive relative positions y, y−δ1, y−δ2. On update insert the resolved position in 1…Q and retain the largest three distinct positions.

Every active resolved bucket member is retained or strictly older than the third retained position. This holds for any subset after squash. A new insert preserves it by keeping the largest three, including any phantoms. Advancing F decrements surviving positions. A disappearing third position cannot leave behind any older live positions. Modular resurrection introduces phantoms only once previous possible live positions have expired. Tiny Q up to 16 passed every encoded row, including unreachable combinations.

This checks only a mathematical summary. The SQ must confirm current occupancy, readiness, age, full address and byte coverage before forwarding. Missing all candidates cannot prove absence if the third position remains. Serialize conflicting updates and preserve the conventional unresolved-store interlock and replay. Measure extra stale probes and stalled fallbacks at real bandwidth and wrong-path update rates. No performance claim or comprehensive novelty claim follows.
