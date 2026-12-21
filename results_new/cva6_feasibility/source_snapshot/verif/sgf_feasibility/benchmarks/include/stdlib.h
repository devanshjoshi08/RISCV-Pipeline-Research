#ifndef CVA6_FREESTANDING_STDLIB_H
#define CVA6_FREESTANDING_STDLIB_H

#ifndef RAND_MAX
#define RAND_MAX 32767
#endif
int abs(int value);
int rand(void);
void srand(unsigned int seed);

#endif
