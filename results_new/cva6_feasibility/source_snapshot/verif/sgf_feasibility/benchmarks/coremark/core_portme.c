#include "coremark.h"
#include "../runtime.h"

volatile ee_s32 seed1_volatile;
volatile ee_s32 seed2_volatile;
volatile ee_s32 seed3_volatile;
volatile ee_s32 seed4_volatile;
volatile ee_s32 seed5_volatile;
ee_u32 default_num_contexts;

static ee_u32 logical_time;
static uint64_t result_signature;

ee_u32 coremark_logical_time(void) { return logical_time; }

static CORETIMETYPE start_time_value;
static CORETIMETYPE stop_time_value;

void start_time(void) {
    cva6_bench_start();
    logical_time = 0;
    GETMYTIME(&start_time_value);
}

void stop_time(void) {
    logical_time = ITERATIONS;
    GETMYTIME(&stop_time_value);
}

CORE_TICKS get_time(void) {
    return (CORE_TICKS)MYTIMEDIFF(stop_time_value, start_time_value);
}

secs_ret time_in_secs(CORE_TICKS ticks) { return (secs_ret)ticks; }

void portable_init(core_portable *p, int *argc, char *argv[]) {
    (void)argc;
    (void)argv;
    default_num_contexts = 1;
    seed1_volatile = 0;
    seed2_volatile = 0;
    seed3_volatile = 0x66;
    seed4_volatile = ITERATIONS;
    seed5_volatile = 0;
    result_signature = 0;
    p->portable_id = 1;
}

void cva6_coremark_result(ee_s16 known_id, ee_u16 list_crc,
                          ee_u16 matrix_crc, ee_u16 state_crc,
                          ee_u16 final_crc) {
    if (known_id != 3 || list_crc != 0xe714 || matrix_crc != 0x1fd7 ||
        state_crc != 0x8e3a) {
        result_signature = UINT64_C(0xfffffffffffffffe);
        return;
    }
    result_signature = ((uint64_t)list_crc << 48) |
                       ((uint64_t)matrix_crc << 32) |
                       ((uint64_t)state_crc << 16) | final_crc;
}

void portable_fini(core_portable *p) {
    p->portable_id = 0;
    cva6_bench_finish(result_signature);
}

int ee_printf(const char *format, ...) {
    (void)format;
    return 0;
}
