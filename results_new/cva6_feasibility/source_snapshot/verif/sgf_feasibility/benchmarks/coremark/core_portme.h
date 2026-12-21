#ifndef CORE_PORTME_H
#define CORE_PORTME_H

#define HAS_FLOAT 0
#define HAS_TIME_H 0
#define USE_CLOCK 0
#define HAS_STDIO 0
#define HAS_PRINTF 0

typedef signed short ee_s16;
typedef unsigned short ee_u16;
typedef signed int ee_s32;
typedef unsigned int ee_u32;
typedef double ee_f32;
typedef unsigned char ee_u8;
typedef unsigned long ee_ptr_int;
typedef unsigned long ee_size_t;

#define COMPILER_VERSION "riscv64-elf-gcc " __VERSION__
#define COMPILER_FLAGS "-O1 -march=rv64imac_zicsr -mabi=lp64"
#define MEM_LOCATION "STATIC"
#define align_mem(x) (void *)(4 + (((ee_ptr_int)(x) - 1) & ~(ee_ptr_int)3))

typedef ee_u32 CORETIMETYPE;
typedef ee_u32 CORE_TICKS;
#define GETMYTIME(t) (*(t) = coremark_logical_time())
#define MYTIMEDIFF(fin, ini) ((fin) - (ini))
#define TIMER_RES_DIVIDER 1
#define SAMPLE_TIME_IMPLEMENTATION 1
#define EE_TICKS_PER_SEC 1
ee_u32 coremark_logical_time(void);

#define SEED_METHOD SEED_VOLATILE
#define MEM_METHOD MEM_STATIC
#define MULTITHREAD 1
#define USE_PTHREAD 0
#define USE_FORK 0
#define USE_SOCKET 0
#define MAIN_HAS_NOARGC 1
#define MAIN_HAS_NORETURN 0
#define ITERATIONS 10
#define PERFORMANCE_RUN 1

#ifndef NULL
#define NULL ((void *)0)
#endif

extern ee_u32 default_num_contexts;
typedef struct CORE_PORTABLE_S { ee_u8 portable_id; } core_portable;
void portable_init(core_portable *p, int *argc, char *argv[]);
void portable_fini(core_portable *p);
void cva6_coremark_result(ee_s16 known_id, ee_u16 list_crc,
                          ee_u16 matrix_crc, ee_u16 state_crc,
                          ee_u16 final_crc);
int ee_printf(const char *format, ...);

#endif
