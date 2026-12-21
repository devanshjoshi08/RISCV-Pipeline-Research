# Two paths, one operation

**Reject on these programs.** None of 4,871 executed conditional sites had the matched shape in the [test](PLAN.md). Of 131 sites with a JAL x0 at the required fallthrough boundary, 98 jumped too far, 32 jumped backward, and the only short one contained an unsupported operation in the arm. That site, minmea PC 7504, executed 64 times with zero direction errors. The [decoder tests](check.py) also construct positive arithmetic and load cases, unequal destinations, control-flow exclusions and signed jump displacements.

The broader single-arm classes contain 219 arithmetic and 61 memory-containing sites. Arithmetic skips account for 36,301 of 251,258 exit-mode misses. The class is deliberately generous, including up to four operations and no guarantee of safe predication. Short-forward predication already exists in [SonicBOOM](https://people.eecs.berkeley.edu/~krste/papers/SonicBOOM-CARRV2020.pdf#page=4). Hence the [separate operand scheduling test](../shadows/README.md).

[Normalized words and per-site results](shapes.csv) · [All modes](images.csv) · [Totals](summary.csv). Run `python3 -B probe.py` and `python3 -B check.py` here. Give probe.py four original image directories to verify the signatures directly against ROMs. This specific search excludes compressed instructions and alternative compiler layouts.
