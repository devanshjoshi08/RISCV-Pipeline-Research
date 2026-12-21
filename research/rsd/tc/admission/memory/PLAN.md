# GSM reversal diagnostic

The unmodified compact table with P12 saved 3,346 direction misses but spent 11,417 more cycles than raw on gsm_dec. Both steer runs requested memory-dependence training at indices 737 and 967. Only P12 requested index 14, with 536,517 instructions committed. Ordinary memory learning preserves the bit until reset. This is an exposed-program diagnostic.

Intervene on index 14 in both histories. First suppress training there, then inject training at the observed committed count, suppressing ordinary writes there. Check an unrequested neighbor, index 15, as a negative control for suppression. Finally use the previously tested rotating clear with native learning. Keep all four paired results. Do not change the main score. Test whether the cycle ordering can change with a common index policy while direction errors still favor P12. This cannot establish the mechanism on any other program.
