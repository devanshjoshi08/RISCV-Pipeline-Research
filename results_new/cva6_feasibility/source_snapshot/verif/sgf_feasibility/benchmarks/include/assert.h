#ifndef CVA6_FREESTANDING_ASSERT_H
#define CVA6_FREESTANDING_ASSERT_H

#define assert(expr) ((expr) ? (void)0 : cva6_assert_fail())
void cva6_assert_fail(void) __attribute__((noreturn));

#endif
