# Two simultaneous appends

The [direct function](dual.svh) implements the enabled W64, K56, period-12 transition twice. Bit zero is newest. The input order is a followed by b. No initial-state invariant is required. From `tc/second` with Yosys or the pinned YoWASP installation in [physical](../../physical/prepare.sh), run

```sh
"${YOSYS:-yowasp-yosys}" -Q -s parallel/proof.ys
```

The [miter](proof.sv) compares all 64 output bits of the direct function to two calls of [the existing function](../encoding/append.svh). All 66 input bits are unconstrained. The [SAT run](proof.log) ended in success on Yosys 0.72 with 2,133 variables and 5,892 clauses. This combinational proof uses binary inputs. It does not check X propagation, the caller's choice of operands, enables, recovery, clocking or achieved timing.

## Derivation

Let E(t) be the conjunction of h[j] = h[j−12] for j from 12 through t. Write A for a = h[11], B for b = h[10], and R for E(55) and h[63] = h[3]. R recognizes an incoming encoded state. For decoding two positions later use the byte P = {h[1:0], h[11:6]}. All outputs below bit 56 are the two-place literal shift.

* After the first append the state is encoded exactly when A and (R or E(62)) hold. Its 55 low bits must repeat and its marker must agree. This follows by substituting the first marker assignment into the second recognition test.
* The second append reaches the short repetition test exactly when A, B and E(53) hold. If this succeeds, it reaches the full test exactly when R or E(61) holds. For an encoded intermediate the full test is automatic. Otherwise the additional equality compares original positions 54 through 61 to positions 42 through 49. If the original was encoded, A would already have made the intermediate encoded.
* If the second append fails the short test, the high byte is the shifted literal h[61:54] unless R or (A and E(62)) holds. In either exceptional case it is P. In particular an original encoded state followed by a mismatching a decodes to the **old** pattern. Substituting a for h[11] here would be incorrect. If the second append passes only the short test, both exceptions are impossible and bit 63 becomes the complement of h[1].
* On a full match the new byte equals P XOR a seven-bit countdown, with zero in the marker position of that countdown. If R holds, the original age is h[62:56] XOR {h[2:0], h[11:8]}. Two saturating decrements give max(age−2, 0). A six-bit subtractor on the high bits preserves the low bit when age is at least two. Otherwise the result is zero. If R is false, E(61) is known and the remaining comparison h[62] = h[50] decides whether this is the second or first full step. The countdown is 126 or 127 respectively.

Thus neither a second comparison of an intermediate history nor a second serial decrement is needed. The explicit tests in the source depend only on the original word and the two appended bits. Wide reductions and the selection of the final byte still have physical costs.
