# Separate replacement effects from exact keys

The [independent audit](../independent/SPREAD.md) found another optimal repair. Keep every row exactly as in literal and XOR only two final tag bits on a match, newest bit into bit 0 and the third distance bit into bit 1. At fixed PC, this should also use all 131,072 keys once. Unlike the complete repair this preserves all row assignments on an identical input. A changed tag can still affect allocation, later histories and replacement.

After seeing the complete results on the eight and nine, compare against literal and complete under full loop override on all 62. Include fixed, full raw and exit raw as controls. This is a test of whether two optimal assignments transfer into similar online performance. It is exploratory. Do not select an application-dependent hash or tune parameters.
