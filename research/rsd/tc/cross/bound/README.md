# Exact error cost of splitting one saturating counter in two

A context x has a pooled counter c and two private counters a,d indexed by a binary feature b. On each request (b,y), compare predictions before updating c and the selected child by a saturating unit step toward outcome y. The other child stays fixed. All counters have states 0 through 2H−1 and predict taken at or above H. Ordinary two-bit counters have H=2. Write g for the child's error indicator minus the pooled indicator and Δ for its sum over n requests. A positive Δ hurts.

Here every sequence of (b,y) is allowed. The result applies to any binary partition, including the adjacent-window flag. A construction below need not be realizable by a single global history.

## Tight finite bounds

For a common starting state q let p = H−q if q<H, otherwise p = q−H+1. This is the shortest distance to a change in prediction. Write u⁺ = max(u,0).

| Initial states | Minimum Δ | Maximum Δ |
|---|---:|---:|
| All equal to q | −(n−p)⁺ | min(⌊n/2⌋, (n−p)⁺) |
| Extremum also over initial triples | −n | min(n, ⌊n/2⌋+H) |

For **each fixed initial triple**, the limiting minimum and maximum errors *relative to pooling*, per request, are −1 and +1/2. These are attainable limiting averages. Other streams can have different limits or fail to converge.

### Potential proof for every H ≥ 1

Let A(z)=(z+1−H)⁺ and B(z)=(H−z)⁺, the misses on infinite constant not-taken and taken runs. Put

    V_A = A(a) + A(d) − 2A(c)
    V_B = B(a) + B(d) − 2B(c)
    V   = max(V_A,V_B).

At least one pooled term vanishes, so 0 ≤ V ≤ 2H. Common initialization has V=0. For each edge s → t,

    2g − 1 + V(t) ≤ V(s).

By complementing states and outcomes and exchanging children it suffices to examine a not-taken request on a. Set m(z)=1[z≥H], so g=m(a)−m(c). The update changes A(z) by −m(z). Hence 2g−1 plus the change in V_A is m(a)−1 ≤ 0. It changes B(z) by 1[0<z≤H]. The change in V_B is at most one, sufficient if g≤0. For g=1, c<H. If c>0 the pooled term decreases V_B by two, giving a net change at most −1. If c=0 then V_B(t)≤0 and V(s)≥A(a)≥1. Both components therefore satisfy the claimed inequality against V(s).

Summing gives Δ ≤ ⌊(n+V(start)−V(end))/2⌋. Also |g|≤1. Under common initialization predictions agree on at least the first min(n,p) requests. Together these prove all inequalities in the table.

### Attainment

Write T0 for a taken request on a, N1 for not-taken on d, and similarly for T1,N0. Use prefixes for short horizons.

- **Common minimum.** By reflection take q<H. Send p copies of T0, reaching (H,H,q). Alternate N1,T0 forever. The pooled predictor misses every later request and both children are always correct.
- **Common maximum.** Send p copies of T0 then p copies of T1. The second block contributes +p. For n>2p and H≥2 insert ⌊(n−2p)/2⌋ pairs N0,T0 just after the first T1. The triple (H+1,H,q+1) returns to itself with gain one per pair. Append an extra N0 for odd remaining length, with gain zero. For H=1 simply repeat T0,T1,N0,N1, gaining on every second request.
- **Independent starts.** The minimum starts at (H−1,2H−1,0) and repeats T0,N1. The maximum starts at (0,2H−1,2H−1) and sends H copies each of N0 then N1, gaining on all 2H. For H≥2 insert pairs T0,N0 between blocks to gain one per extra pair and append N0 if needed. For H=1 continue from all zero with the common maximum sequence.
- **Any fixed start.** At most 2(2H−1) not-taken requests suffice to zero all counters by training each child. For the lower limit follow the common minimum. For the upper limit repeat the common maximum's pair forever after entering its cycle. This finite preparation does not change the limiting average.

## Exact two-bit transient for each initial triple

For H=2 define Z(s)=max(0, min(a,d)−1, 2−max(a,d)). Over all sequences from s,

    maximum Δ = ⌊(n+V(s))/2⌋   for n ≥ 3
    minimum Δ = −n+Z(s)        for n ≥ 5.

[check.py](check.py) is a finite proof. Starting with both extrema zero at horizon zero, take the max or min over all four requests of g plus the next state's corresponding extremum at the preceding horizon. This also gives exact answers for shorter horizons. The script checks the displayed base cases at 3 and 5 on all 64 states and verifies the following identities over all 256 edges grouped by source.

    V(s) = max over requests of (2g−1+V(t))
    Z(s) = min over requests of (1+g+Z(t))

Substitution proves induction since integer floor commutes with a finite maximum. The thresholds cannot be uniformly decreased. For example, the maximum at (0,0,0) after two requests is zero. At (3,0,0) the minimum after four is −3.

Run `python3 -B tc/cross/bound/check.py` from the repository root. The additional H=1,3,4,5,8 finite sweeps check the constructions and the general proof on small instances.

## Limits and prior work

- Summing the upper bounds over x is valid for independent counters with aligned request streams. Equality need not survive constraints linking successive histories. An unchanged finite table can evict other contexts, change providers or delay training. These bounds say nothing directly about its error count or cycles.
- Binary splitting is essential. For H=2, five children initially at 1 with pooled state 1, alternate five T requests and five N requests, visiting every child once in each block. The children miss all requests. After startup the pooled predictor misses two per block, so Δ/n approaches 3/5.
- [Sprangle et al., The Agree Predictor, ISCA 1997, §2](https://bpb-us-e1.wpmucdn.com/sites.gatech.edu/dist/8/175/files/2015/08/AgreePredictor.pdf?bid=175) already distinguish positive and negative interference in shared prediction tables. [Feder and Federovski, ISIT 1998](https://doi.org/10.1109/ISIT.1998.708729) give finite-horizon analysis of saturated counters and finite windows. [Mitra and Roychoudhury, WCET 2002](https://www.cs.york.ac.uk/rts/wcet2002/papers/abhik.pdf) bound mispredictions using program control-flow constraints. The specific question here is the exact signed difference between pooling and a binary split on the same interleaving. No priority claim follows from this limited comparison.
