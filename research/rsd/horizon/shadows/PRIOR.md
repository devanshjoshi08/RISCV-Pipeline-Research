# Can a predicated short instruction ignore its dead input?

**Recommendation.** Avoid claiming novelty for dynamic short forward branch predication, avoiding a third integer read, or recognizing unused source dependencies. A narrower test remains worthwhile if actual scheduler traces show headroom. Hold branch selection and integer read bandwidth fixed, and compare ordinary BOOM-style issue against issue conditioned on a resolved predicate value. I found no basis to claim priority for that rule either.

## Closest implementation

[Zhao et al., SonicBOOM, CARRV 2020, Fig. 3](https://people.eecs.berkeley.edu/~krste/papers/SonicBOOM-CARRV2020.pdf#page=4) convert a short forward branch into a predicate producer and predicate the instructions it skips. Each shadow instruction writes the computed result or copies the preexisting value into its new destination. This still involves separate producer and shadow operations. A proposal fusing them into one operation needs a separate accounting of the comparison sources.

* The [v3 decoder](https://github.com/riscv-boom/riscv-boom/blob/master/src/main/scala/v3/exu/decode.scala#L488-L501) and [eligibility test](https://github.com/riscv-boom/riscv-boom/blob/master/src/main/scala/v3/exu/decode.scala#L640-L644) restrict otherwise shadowable instructions. A free second source can hold the old destination. With rs1 equal to rd, the active operation already consumes that value. ADD rd,x0,rs2 can become a move with the first source repurposed. The [ALU](https://github.com/riscv-boom/riscv-boom/blob/master/src/main/scala/v3/exu/execution-units/functional-unit.scala#L409-L424) selects the appropriate source on a skip.
* The [v3 issue slot](https://github.com/riscv-boom/riscv-boom/blob/master/src/main/scala/v3/exu/issue-units/issue-slot.scala#L180-L226) gates an ordinary single operation on p1, p2, p3 and ppred. Predicate wakeup by tag conveys readiness. The [v4 ordinary path](https://github.com/riscv-boom/riscv-boom/blob/master/src/main/scala/v4/exu/issue-units/issue-slot.scala#L122-L130) also requires the integer operands and predicate when enabled. Split memory cases have distinct rules. These links refer to the moving master branch and describe the feature when enabled.

## Precedents and limits

[Quiñones et al., ICS 2006, §§2–3](https://people.ac.upc.edu/jmanel/papers/ics06.pdf#page=4) combine confident predicate prediction, early cancellation on predicted false, recovery and conditional moves for uncertain predicates. They also describe selecting among multiple mappings at consumers. [Kim, 2007, §2](https://hps.ece.utexas.edu/pub/TR-HPS-2007-003.pdf#page=32) discusses the four possible inputs including predicate for a binary operation and splitting operations. These works address predicated execution with different ISA and compiler assumptions. [Dataflow Predication, MICRO 2006](https://www.cs.utexas.edu/~mckinley/papers/predication-micro-2006.pdf#page=4) provides another precedent for guarded alternative producers supplying one consumer in an explicit dataflow network.

[US8977837B2, 2015](https://patents.google.com/patent/US8977837B2/en) addresses the same missing-input hazard for conditional loads with address operands and an alternative old destination. It allows issue with an unavailable operand and recovery if the selected outcome requires that operand. This directly challenges a broad early-issue claim. A resolved-predicate implementation can avoid this particular speculation and recovery. [US9367314B2](https://patents.google.com/patent/US9367314B2/en) also documents hardware short forward branch predication. These are technical disclosures, with no conclusion about patent scope.

## Exact question left to test

For a side-effect-free single-arm integer operation use a fresh destination and retain ordinary issue constraints. Define go to mean that the original arm executes. The necessary data readiness condition is

    predicate_valid && (go ? active_sources_ready : old_rd_ready)

On the active path, old rd remains required if it is an active source. The scheduler needs the predicate value for both already-resolved and newly woken inputs. Include value transport, bypass timing, suppression of unused reads, replay and squash handling. A general binary with a distinct old destination needs at most two simultaneous integer reads after selection, but three possible source names and readiness information or deferred lookup. Predicate transport adds cost. Restricting to BOOM-style operands avoids that third integer name.

If the predicate is already known at rename, skipping the destination mapping on a skip can preserve the old mapping, subject to precise retirement. With unresolved predicates and younger consumers already renamed, merely switching the map later cannot fix captured tags. Alternatives include delaying rename, speculative mapping with recovery, a select operation or complementary guarded producers with exclusive completion.

First measure surviving eligible operations where only the unselected source is late when the predicate value and required data can actually reach issue. Count available issue slots and downstream consumers separately. Compare identical admitted shadows under both readiness policies, ordinary prediction and a split implementation. Check retirement, replay and timing costs before attributing cycles. If both inputs generally arrive before the predicate, drop the proposal. A count of eligible PCs alone supplies no evidence of speedup.
