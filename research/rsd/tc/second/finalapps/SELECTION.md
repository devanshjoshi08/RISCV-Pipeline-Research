# Supplemental RV32 selection

Frozen on 2026-12-20 after inspecting public sources and the two pre-existing manifests, before any candidate was compiled, sized or run. This is a post-refinement transfer test. The 45 original programs and nine newapps programs are excluded. Repeated domains such as parsers and compression are allowed, but no previously used application source is included. All eight candidates below are attempted and all eligible candidates retained. There are no replacements.

| Name | Source | One deterministic unit and intended check |
|---|---|---|
| fannkuch | LLVM test-suite BenchmarkGame | Upstream permutation routine at n=7. Check maximum flip count independently. Reduce n to 6 if over limit. |
| sieve | LLVM test-suite Shootout | One run over the upstream 8192 bound. Compare printed prime count with trial division. |
| sqlend | SQLite complete.c | 256 complete and truncated SQL fragments including comments, quotes and triggers. Compare each completion bit. |
| fix16 | libfixmath | 1024 signed fixed-point pairs. Compare multiply and divide results to integer arithmetic. |
| tlsf | Matt Conte TLSF | 512 allocation and resize requests interleaving 24 slots. Check retained contents and allocator consistency. |
| fastlz | FastLZ | Compress and expand 8192 bytes of mixed runs, records and literals. Check size and byte equality. |
| optparse | skeeto/optparse | 96 command lines. Compare short and long options, arguments and positional results. |
| rectpack | stb_rect_pack | 160 rectangles. Check packing coordinates against a separate skyline model. |

Use unchanged RV32IM, reset and memory layout from newapps. Require a 64 KiB ROM image and all static and stack accesses within 128 KiB RAM. Require deterministic verification with no trap or unwritten RAM read, failure after an injected low-bit error in a named result, and trace agreement of the C interpreter and Unicorn. The static limit remains 96 KiB. Target at least 500,000 retired instructions and at most 2,000,000, with no more than 128 identical work-unit repetitions. Use the smallest positive repetition count reaching the target based on functional replay. If needed for one unit to fit, halve generated case counts down to 1/16. Exclude any unresolved build, verification, license, source overlap or size failure and record it. Driver fixes and supported configuration changes are allowed for portability and correctness.

Only individual source and notice files at pinned revisions enter scratch. No RTL or predictor results enter selection, sizing, correction or acceptance. The hardware cycle timeout and any later differences between predictor modes are separate assessments.
