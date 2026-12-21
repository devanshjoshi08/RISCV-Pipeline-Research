# E26 · Code layout and duration

The [same frozen RSD binary](../e23/build.sh) ran 122 jobs. [layout.sh](layout.sh) tests all 18 development images relocated by 4, 64 and 256 bytes (108 jobs) and the seven extended kernels at four times their repetition count (14 jobs). [Paired numbers](../discovery/results.txt) show geometric-mean cycle savings of 0.425%, 0.411% and 0.508%, respectively. Long jobs saved 0.684%, with two wins, four ties and a regression. These reuse programs and data. Layout changes can change the path through memory training.

On the eight transfer programs, [a separate compiler experiment](../compiler/README.md) found the gain dropped from 2.031% to 0.835% under size optimization, with a large change in cover. These are tests on E23 before the E27 lane correction. No affected second-lane updates occurred on the eight original transfer images. Alternate compilation may change that property.
