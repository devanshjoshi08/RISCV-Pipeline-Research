# Cross-address supplementary inputs, selection before execution

Freeze these six tests after the original 62 programs were exposed and before functional sizing, branch tracing or RTL execution of any new test. Existing ROM and RAM limits stay in force. Use one benchmark invocation per image. Size from public data using only fit, functional validity and instruction length. Never use site counts, predictor outcomes, timing or test-minus-control differences to choose or size a test.

| Program | Data in original order unless specified | Independent expected output | Initial size and fallback sequence |
|---|---|---|---|
| smaz | Lewis Carroll's Alice from Chapter I onward | Independent greedy dictionary compression in Python and exact decoded bytes | 24,576 bytes, then 16,384, 12,288, 8,192, 4,096 |
| quadsort | Vim help index sorted stably by the document filename, each filename given its lexicographic integer ID | Full Python stable permutation of original row indices | 12,288 rows, then 8,192, 6,144, 4,096, 2,048 |
| tinyregex | Evenly spaced symbol rows across curl's release history with fixed symbol and version queries | Python re first-match offsets and lengths including misses | 768 rows, then 512, 384, 256, 192, 128, 96, 64, 32 |
| gifstb | NASA astronaut photograph converted to a grayscale interlaced GIF | Every decoded RGBA pixel against the grayscale samples | Square sides 136, 128, 120, 112, 96, 80, 64 |
| tomlc99 | Cargo's own Cargo.lock, truncating only between complete packages | Python tomllib package contents, fields and dependencies | 96 packages, then 80, 64, 48, 40, 32, 24, 16 |
| yxml | Unicode English locale document prefix with pending elements closed | Full event serialization from Python Expat | At most 28,672 source bytes, then 24,576, 20,480, 16,384, 12,288, 8,192, 4,096 |

Use the first size in each row fitting ROM, stack and static data, returning the expected answer within six million SoomRV reference instructions and passing all other checks. Two million is a target. Retain the largest valid shorter case if needed, and mark it. Only reduce for size, time or memory constraints. Fix portability and harness defects in place and report any changes. Do not skip invalid data or remove failed checks. Report all exclusions and do not replace candidates. No repeat-to-length loops or synthesized branch kernels.

Require exact output verification on the RV32 binary, a failing check after one output bit flip, agreement between the retirement interpreter and Unicorn under the existing reset contract, correct executable and RAM ranges, zero previously unwritten RAM reads and distinct binaries from the previous suite. Attempt a second build in a fresh directory. Archive source URLs, revisions and SHA-256 digests, not external data, upstream code, ELF files or traces. The cohorts share a toolchain, startup and support code. This selection is purposive. Data origin and program size cannot establish behavioral independence or performance.
