#pragma once
/* puff uses longjmp only on truncated streams. Treat that path as failure. */
typedef void *jmp_buf[5];
#define setjmp(env) __builtin_setjmp(env)
#define longjmp(env, one) __builtin_longjmp(env, one)
