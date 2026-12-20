# E21 · Ten-bit history screen

[Design](DESIGN.md) · [Scoring](score.csv) · [Transitions](history.hpp)

Eleven RV32 kernels, four placements and two service delays form the development sample. Each unique mode and predictor starts cold. Tables train in program order with the pre-branch state, rereading the current provider when an update becomes due. These correct-path runs know which instructions are conditional. They are useful for prioritizing full-core tests and have no cycle estimates.

With compact TAGE, raw ten-bit history incurred 21,111.5 pooled errors averaged over layouts. Mode 5 with k=4 and no alternating-pattern recognition reduced that to 18,971 and reduced the mean per-program error rate by 0.614 per thousand instructions. Eight program means improved, three worsened. With a delay of 16 instructions the difference was −0.629 errors per thousand. The simple two-run encoding made things worse. With 30 raw bits the predictor did substantially better than either ten-bit method, requiring 20 additional bits per direct checkpoint. This gap demands explicit comparison in RSD.

The search examined 47 ten-bit configurations per backend, including raw history, and the wider TAGE control. Layouts are related observations. Report the full parameter search when discussing the best data-dependent choice. Mode 5, k=4 was selected on the compact TAGE development results. It is not chosen afresh for each program or comparator. The screen includes a no-duration control (3), a fixed field split (4), an age that saturates (1), reconstruction on exit (2), and a two-run code (7). Mode 30 is used only for the longer raw comparator. The special labels k=3 and motif=0 are dummies for modes 0, 7 and 30.

Compile screen.cpp with C++17. Run once on each directory of E19 branch streams in lexical program order. The four screen CSVs contain the per-program counts. Run score.py to reproduce score.csv. The raw ten-bit conditional histories are identical to E20 for the shared models.
