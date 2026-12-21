# State capacity and adversarial checks

These are implementation and review notes. The [prior proof](../../proof/README.md) and [E28 audit](../../audit/e28.md) hold at their stated parameters. The capacity bound concerns **information recoverable from the history word alone**. Training tables, PC, an external counter, an iteration number supplied by a trace or a checkpoint could all carry more information. A predictor need not use everything the decoder recovers.

## Specification

A stream of binary outcomes enters an updater one event at a time. Write its newest bits first as x[0], x[1], …, with unlimited older zeros at reset. A period p need not be the least period. Let Lp be the first position i ≥ p with x[i] unequal to x[i−p], or infinity if none. For example 12 identical zeros after a single one can have L2 equal to 12. Twelve input events alone do not establish twelve loop iterations. Histories include exactly the events supplied to the updater.

Use W bits, M = W−1, a nonempty set of periods P ⊆ {1,…,K}, 1 ≤ K ≤ M, and cap C ≥ W. Require the most recent M bits and the vector of min(Lp,C) for all p in P. Two useful, alternative additional requirements are

* The newest K bits are stored literally.
* All W raw bits can be decoded whenever no p matches the newest K. Bit positions are unrestricted.

Either requirement separately gives the following bound when each K-bit match has a unique infinite continuation towards older bits. E23 and [PhaseUnion](union.hpp) satisfy both.

**C ≤ M + 2^(M−K).** In particular, 30/22 gives 157 regardless of the number of compatible periods. This invariance comes at a cost. Each extra distinct template phase removes the promise of raw recovery from another K-bit class.

| P | Implementation mask | Distinct matching K-bit words | M-bit contexts losing bit M | W-bit codes in matching classes |
|---|---:|---:|---:|---:|
| 1,2 | 4 | 4 | 508 | 1,024 |
| 1 through 5 | 56 | 52 | 6,604 | 13,312 |
| Divisors of 12 | 4,096 | 4,096 | 520,192 | 1,048,576 |
| 1 through 12 | 8,064 | 8,032 | 1,020,064 | 2,056,192 |

A mask has bit p for each tested period. Every divisor of p implies a match at p when that divisor matches. Mask 4,096 alone does **not** cover periods 5, 7, 8, 9, 10 or 11 in general. To request individual divisor lengths through the C++ API, include their bits in the constructor. Redundant divisors are removed only from the matching loop. The RTL uses the reduced masks. State counts are exact counts of possible words. Event frequencies in measured traces can be very different.

## Independent argument

For one p, change coordinates from x to its p newest bits followed by the binary errors e[i] = x[i] XOR x[i−p] for i ≥ p. This is invertible by scanning towards older bits. The error string starts with Lp−p zeros unless it is all zeros. Pushing y inserts y XOR x[p−1] at its front and shifts every older error one place. Thus Lp becomes p if y differs from x[p−1], and otherwise grows by one until capped. Caps for different p can be maintained simultaneously. Their updates need only the preceding M-bit raw suffix and the lengths. A new W-bit raw word is always obtained by appending y to those M bits. This recurrence proves that equality of required outputs is an equivalence under every continuation, including the extra W-bit condition. No extra state is needed for a deterministic online update. This conclusion need not hold for caps that vary with the current phase, as shown in [the extensions](extensions.md).

A matching K-bit suffix determines the older bits of its periodic extension. For several periods we require that all such extensions agree for the same K bits. A sufficient test for every pair p,q is K ≥ p+q−gcd(p,q), by [Fine and Wilf](https://doi.org/10.1090/S0002-9939-1965-0174934-9), also stated in [Rivals and Rahmann, Theorem 1.1](https://www.lirmm.fr/~rivals/PUBLI/FILES/RivalsRahmannJCTA03.pdf#page=3). A single p only requires K ≥ p. The pairwise threshold is 8 for periods 1–5 and 22 for 1–12. The largest pair is 11 and 12. A period-12 match at K=22 tests ten equalities. It can occur before two complete copies, which matters for interpretation. The original C++ assertion and RTL contract require 2p ≤ K. The new C++ class and the explicit RTL tests below cover the relaxed domain.

Fix a matching K-bit suffix and write B=2^(M−K). There are B ways to fill the M-bit raw word. For B−1 of them all Lp values are already known. For the one exact continuation all matching periods have the same length, from M up to C inclusive. Each unsaturated case is realized by flipping precisely the next older bit. Every requested value can therefore occur after a sufficiently long finite input. Required classes per suffix are

    (B−1) + (C−M+1) = B + C−M.

Literal K permits only 2B codes here. Alternatively, if A suffixes match, the nonmatching suffixes require (2^K−A)·2B distinct codes for exact W. The remaining A·2B must cover A·(B+C−M). Either gives C ≤ M+B. At C=M+B and with exact W outside K, every state is occupied and there is no room for further distinctions, even with arbitrary bit positions. Literal K alone exhausts only the matching classes. For W=4, K=2, P={1} and C=5, the two matching classes require eight codes. Storing just M=3 bits for the two other classes uses four more codes, leaving four unused. An empty period set would impose no age constraint.

A second way to account for the tradeoff starts with the 2^W raw words. In each of the A fully periodic W-bit words, distinguishing W through C adds C−W classes. Each lost distinction of the oldest bit elsewhere can free at most one class since M bits must still be decoded. Hence **at least A·(C−W) different M-bit contexts must lose the oldest bit**. This is attained. Under the two E23 guarantees the losses are exactly the contexts matching K but failing before M. At L=M the older bit is known to break the template. At L≥W it is known to match. Only the intermediate L in [K,M−1] lose it. A failure of the K test is sufficient, but unnecessary, for exact W recovery.

Without either extra requirement the general count is 2^M + A(M)·(C−M), provided uniqueness holds by M. Here A(M) counts distinct matching M-bit words. When extensions are already unique at K, A(M)=A. Otherwise, as for periods 11 and 13 at K=22 and M=29, a match can split before M. For p=2 and W=30 this permits 134,217,757. The K=p construction attains it by giving up the oldest bit on all broken M-bit contexts. Requiring all W bits everywhere forces C≤W.

## Achieving the bound

Take C=M+B, with the unique-extension condition at K. For a smaller requested cap the same construction can retain C internally and clip the output.

Let R be the W-bit extension of any matching K-bit suffix. No match stores raw W. A match that breaks before W stores raw M and the complement of R[M] at bit M. A full match stores R XOR ((C−L) << K), with L the common capped length of the matching periods. The high bit agrees with R only for full matches. Thus every M-bit suffix and every Lp below M can be reconstructed directly. For a period matching through M, the high bit separates Lp=M from Lp≥W. In the latter case the XOR field gives C−Lp.

Append y to recovered M to reconstruct W. No new match or a short match can be handled using only these bits. With a full new match at p, the previous M bits must also match p. If the old state was full at q, the p and q extensions agree through the previous M and therefore everywhere. The new capped age is the old one plus one, clamped at C. If the old state was short the new age is W. This justifies sharing one countdown even when a different comparator wins priority. Upon a raw exit the register is exact on that same update. Learned tables can still differ indefinitely.

Zero reset represents an **already saturated all-zero history**. The cap cannot separate 157 from 158 or longer. A concrete pair for p=2 consists of a one followed by 157 zeros versus a one followed by 158 zeros. Both reach code zero. The same issue applies at the start before any input. For a finite post-reset count, see [extensions](extensions.md). Control 39 stores the exact template instead of an age at full match. It preserves M and distinguishes length only through W. A wrapping countdown cannot satisfy the capped-length contract.

## Evidence and limits

* [verify.cpp](verify.cpp) stresses [union.hpp](union.hpp) independently. It builds templates by bit indexing, constructs uncompressed witnesses for each special code and checks both successors against a direct scan of the true stream. For every raw word outside K the next length after a new match must be K, which permits independent modular indexing of its marker. All states and inputs are tested for each 30-bit target family. The small-width pass also compares to the original C++ implementation wherever its assertions admit a singleton. The [original proof](../../proof/results.txt) separately enumerates the original 30-bit C++ model.
* [invariant.sv](invariant.sv) compares [phase.svh](../../synthesis/phase.svh) and [union.svh](../run/union.svh) with a direct 157-bit stream specification. It checks zero reset, the current and next decoded M, and the exact next representation with 158 free inputs. The reference scans every requested period including divisors. Its tie priority is opposite to the RTL. The resulting inductive statement applies at every stream length. It does not establish recovery of a pipeline's particular speculative history.
* [classes.py](classes.py) counts outputs by complete enumeration on small windows, checks deterministic successors and compares nonuniform caps to Moore minimization. It computes an explicit failing example beyond the compatible range. [verify_oneshot.cpp](verify_oneshot.cpp) checks a separate collision placement against all 30-bit raw words split by every compatible age.
* Run `./run.sh` here with Python 3, C++17 and Yosys on PATH. Set CXX or YOSYS to override a tool path. [results.txt](results.txt) contains code digests and measured counts. See [extensions](extensions.md) and [prior work](prior.md) for scope and counterexamples.
