# Conditional service bounds for a fixed CPU timing graph

2026-12-23. Independent review of `../memory/capacity.cpp`, `pressure.hh`, `arbitrary.cpp` and `../frontier/cut/model.hh`. The inequalities are valid for the stated graph and service contract. There is no general guarantee for a hardware cache or a dynamically rebuilt miss stream.

## Proof and stronger control

Let a paid fill i require a separate lane for pᵢ contiguous cycles from a launch no earlier than rᵢ. There are K identical lanes. Sort the paid jobs of a retirement prefix by release. For every release suffix s of that prefix, all jobs in the suffix must fit between rₛ and prefix retirement T. Thus

* T ≥ rₛ + ceil(Σpᵢ / K). For sorted releases, maintaining the maximum of K rₛ minus work before s gives this bound incrementally.
* For each size c, shortening every job of at least c cycles to c cycles and omitting smaller jobs yields T ≥ rₛ + c ceil(N≥c / K). Round-robin slots implement the exact earliest prefix completion of the equal-duration relaxation, since the jth finish is c plus the maximum of release j and finish j−K.
* A stronger check replaces each job by floor(pᵢ/c) pieces of size c, all released together. They fit within the original job's contiguous slot. Substitute the sum of piece counts for N≥c. This can strengthen the lower bound even after taking the maximum over c and the work bound.

Take the maximum over suffixes. In the monotone case, prior bounds from thresholds untouched by the current job carry forward through previous retirement. In arbitrary.cpp the frozen prefix can advance when every subsequent job has release at least the current monotone floor. At each instruction the graph advances only via max and nonnegative offsets on older events. By induction, a lower time at every predecessor gives a lower bound on each new release. Relaxing release times cannot make any earlier schedule infeasible. A separate schedule with nonoverlapping lanes under its own recomputed releases provides an upper makespan witness.

Run `python3 schedule_check.py | cmp - schedule_check.txt`. An independent enumeration of 13,941 fixed-release examples found no ordering violation. The split test strengthened 1,401 cases, eliminating only 12 unresolved gaps. Mixed-duration FIFO was suboptimal in 2,186 constructed cases. Two lanes and simultaneous durations 13, 13, 170 give FIFO 183 and optimum 170. These are synthetic checks, not workload statistics or a proof of the full implementation.

## Limits and prior work

* Earliest release from a rename window assumes advance address knowledge and available future control flow. Gating at the most recent fixed misprediction still ignores address production. The ancestor variants constrain some of these start times. Warmup starts service with zero backlog, even for requests released before measurement. The original CPU span has no added lane pressure.
* `each_fill` tracks predecessor availability. After static tag eviction, another paid L1 miss can reference a pending lower-level origin. Concurrent requests to one line can merge on real hardware. HOLD reserves through the later of predecessor availability and service finish, allowing overlap. It does not postpone service start until data is available. Count affected jobs and bound or deduplicate repeats before mapping K to actual MSHR entries. [MICRO 2006, Figs. 2–3](https://iacomaweb.web.engr.illinois.edu/iacoma-papers/micro06_mshr.pdf) separates primary and secondary misses.
* Future reservations with hole filling are offline feasible schedules. Per-lane append does not enforce a single FIFO across lanes for nonmonotone releases. Fixed charge, duration, distinct services, independent store resources, unlimited request issue bandwidth and no speculative pollution are part of the contract.
* [Carlier, 1987](https://www.sciencedirect.com/science/article/pii/0377221787902438) studies release-date scheduling with tails on identical machines. [Derrien et al., Prop. 1](https://albanderrien.fr/files/2013_CPDP_AlbanDerrien_Characterization.pdf) derive energy bounds from minimum intersection with a time window. For a job of duration p with release r and latest start l, any [a,b) must contain at least max(0,min(p,b−a,r+p−a,b−l)) of its service. [Cimple](https://people.csail.mit.edu/rinard/paper/pact18.pdf) discusses memory throughput and concurrency via Little's law. [Ghose et al., ISCA 2013](https://www.csl.cornell.edu/~martinez/doc/isca13-ghose.pdf) prioritize critical loads by ROB-head blocking.

A potential contribution is quantifying the attainable speedup interval under explicit architectural release and queue constraints, then verifying that those constraints explain realistic simulation results. The scheduling principles themselves are established.
