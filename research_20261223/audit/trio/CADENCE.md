The post hoc direct-cadence challenge is a second diagnostic. Same 480 ADD delay, two layout seeds, six trials per layout, only +64 controls, only writers 0,2,3. Odd reader IDs only.

- 1,3,5 as in add.cc, direct ACK, DONE-only and DONE then one ACK. 
- 7,9,17 restore the dependency of the next request on the actual poll response using a single opaque LDAPR loop counting attempts. In 7 next request consumes returned x27 via x26.
- 11 as in 17, plus two XORs of the actual response into the post-DONE ACK address, final address unchanged.
- 13 as in 1 plus no-op after C++ poll. Compiler reuses the expected sequence anyway, negative control.
- 19 counts attempts exactly as 7 but forwards the expected sequence to the next request and still consumes the poll result in its checksum.

Primary diagnostic is the direct early LDR effect, 240 writer ADDs, 7 vs 19 and vs 1. Compare 11 vs 17 for architectural post-read dependence. Confirm checksums. Cadence is a mechanism test as the original finding is already known.
