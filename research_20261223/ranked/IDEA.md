# Finite block verification with a hidden integer ticket

At a node the proposal Q and target P are integer multiplicities over categories, each summing to T. T may differ by position. A legal proposal ticket is a label x and rank 0≤u<Q(x). Use a fixed bijection B to target tickets (y,v) which leaves common ranks u<min(Q(x),P(x)) unchanged. The remaining sources only originate in Q>P labels and end at P>Q labels. A scalar construction pairs both lists in category order. For product rows, see the [one-splice recursive version](../frontier/music/EXACT.md). This section is a mathematical experiment about exact discrete laws. The cost of multiword arithmetic and availability of sufficiently many random bits are distinct issues.

## Inside one wave

Let M=N=1, R=0. For each proposal append the current Q(x)-ary digit u as the most significant digit. Set R←uM+R, N←min(MQ(x),NP(x)), M←MQ(x), using the old M in each expression. Save each old M,N. Here M counts all private ranks at the prefix given the proposed labels. N counts maximal surviving ranks through this prefix. The recurrence is the integer form of the clipped product. A full arrival rank R<N commits all labels.

Otherwise visit the last row with rank R, M,N now denoting the saved prefix values *before* the row. Split u,r=divmod(R,M). Compute (y,v)=B(x,u) and D=vM+r−NP(y).

- D<0 commits the earlier input labels and y, and terminates the backward traversal.
- D≥0 defers y. Its provisional rank and the new prefix residue are d,s=divmod(D,M−N). Continue leftward at rejected prefix rank N+s.

For fixed earlier label histories assume all source rank vectors conditional on the complete proposed labels are uniform over their mixed radices. At the last row, under the bijection exactly the target region [0,NP(y)) is eligible for emitted y. Of it, the first min(MQ(y),NP(y)) ranks arrive via an unchanged token, and the rest through a correction. All of the former have already been removed by the survival test. This proves the usual accepted boundary and correction law at that row. For each y, the leftover region has exactly (M−N)P(y) slots, mapped bijectively to every pair of a rejected prefix rank and a new proposal rank d. Thus after summing over x, the earlier prefix sees its complete set of rejected ranks and the deferred ticket (y,d) is uniform conditional on earlier information. This supplies the induction. Zero probabilities simply give empty regions. No division by zero occurs at a legal deferral, and the first row cannot defer.

This construction preserves the target and the first-wave accepted-length law. It can correlate rejection with the erroneous x differently from the [randomized choice](../sweeps/PLAN.md), and thus change expected calls over many waves. [An independent exact example](../audit/rankbv/count_witness.py) shows both signs.

## The cross-wave trap

**Do not retain all provisional ranks without a new proof.** A stale proposal row later in the same window can be a function of the old labels at earlier columns. A provisional rank can reveal those old labels even given the new labels. On the next wave it is no longer sound to model the rank vector as uniform conditional on the proposal laws and labels. [Independent minimal witness](../audit/rankbv/small.py) has four positions, Q fair binary, P deterministic one at the start or after a zero and fair after a one. All 16 input tapes yield 1011 five times and 1101 three times, each expected four. Total variation 1/16. Refreshing only changed labels also fails. Replacing the private rank of every retained y by a new independent uniform below P(y) restores the rank hypothesis and the triangular proposal invariant. Old private ranks must never steer the next policy. The naive bug concerns multi-row rank folding. It does not arise in ordinary first-mismatch verification which updates every unreached row with its own unexamined ticket.

## Lower-entropy repair to test

A scalar ascending surplus match sends each x→y from one interval to one interval of destination ranks [l,h). Given x,y and the propagated prefix residue s, the provisional d is uniform over the integers in

    [ceil((lM−NP(y)−s)/(M−N)), ceil((hM−NP(y)−s)/(M−N)))

intersected with [0,P(y)). This follows by solving vM+r=NP(y)+(M−N)d+s for v∈[l,h), 0≤r<M. The remaining reservoir can be enlarged with independent bits and converted exactly into a fresh rank below P(y). For interval count c, the expected fresh information before rounding is log₂(P(y)/c). An exact rejection recycler keeps unusable remainders. A trivial no-reset case is P(y)≤Q(y) where no other x can have supplied y. For a non-interval product map arbitrary preimages need extra work. A full reset remains valid. Conditional on the emitted boundary and updated labels, new ranks must be independent of all old labels and available control information. Test this by exact enumeration including previous latent labels. Do not present minimal expected bits or an implementation advantage without proof.

### Correction at 11:57 UTC

**Uniformizing d alone is insufficient in general.** Conditioning on the old label can bias *both* d and s. The s sent left can expose its old source through a different earlier label. This risk is real, as demonstrated by [a five-row counterexample](../audit/rankbv/target_5.json) to selective local resets. A full independent rank reset for all deferred labels at the end of the wave remains valid, since only the resulting proposal law for each y, conditional on earlier records, needs to be preserved then.

The audit team's stronger repair converts the **whole** provisional D before splitting it, conditional only on the source, destination and old prefix. Its interval is

    [max(0,lM−NP(y)), hM−NP(y))

within [0,(M−N)P(y)). Subtract its lower endpoint. Entropy-recycle the resulting reservoir to the full enclosing size, then divmod by M−N. This gives independent d and s even given the old label. Induction from the right now makes the prefix rank uniform among rejected ranks given every old label and the entire already-deferred suffix, and d uniform given every old label and all selected new labels. Coin usage depends on the interval. Runtime and private draws are unsuitable as policy inputs. The number of fresh bits used by a doubling scheme is unbounded in the worst case. This avoids claims of fixed-time exactness for this part. For non-interval preimages, use interval unions and rank or a full draw. Evaluate the integer cost before considering hardware.

### Finite checks at 12:15 UTC

[Whole-interval conversion](range.py) agrees with 44,058 scalar-band checks, plus 4,851 small source and target range pairs [here](check.txt). Independent repeated-wave examples are in [the audit](../audit/rankbv/recycler.txt). The converter doubles a uniform residual range by appending one independent bit at a time. Once it covers the target, emit if within the target and subtract that target from both rank and range on overflow. For a source width c no larger than the destination T, the expected bit use is the sum over j≥0 of (2^j c mod T)/(2^j c). It is less than log₂(T/c)+2 by summing the initial unit terms and the geometric tail. This is about recovery of a uniform integer, not implementation cost. Private conditional information can leak through scheduling. A [timing counterexample](../literature/ranked/timing.py) rules out choosing a later policy from hidden-rank runtime alone.
