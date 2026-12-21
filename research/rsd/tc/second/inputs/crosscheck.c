/* Independent replay with Unicorn 2.1.4, using one startup MISA adjustment.
 * No instruction bytes are patched. Every nonzero destination except the CSR
 * result itself is checked on entry to the next instruction.
 */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unicorn/unicorn.h>
#include <unicorn/riscv.h>
#ifdef NDEBUG
#error Enable assertions
#endif

typedef uint32_t U;
typedef struct { U pc, insn, next, rd, value, flags; } Row;
_Static_assert(sizeof(Row) == 24, "six uint32 fields");
static Row last;
static unsigned char rom[65536];
static U count, writes, adjusted, finished, taken, cond, jumps, indirect;
static FILE *trace;

static void ok(uc_err result) {
    if (result == UC_ERR_OK) return;
    fprintf(stderr, "Unicorn error after %u at %08x, %s\n", count, last.pc, uc_strerror(result));
    abort();
}

static U reg(uc_engine *uc, U r) {
    uint64_t value = 0;
    assert(r < 32);
    ok(uc_reg_read(uc, UC_RISCV_REG_X0 + r, &value));
    return (U)value;
}

static U branch(uc_engine *uc, U w) {
    U x = reg(uc, (w>>15)&31), y = reg(uc, (w>>20)&31);
    switch ((w>>12)&7) {
        case 0: return x == y;
        case 1: return x != y;
        case 4: return (int32_t)x < (int32_t)y;
        case 5: return (int32_t)x >= (int32_t)y;
        case 6: return x < y;
        case 7: return x >= y;
    }
    abort();
}

static void visit(uc_engine *uc, uint64_t addr, U width, void *opaque) {
    (void)opaque;
    assert(width == 4 && addr >= 0x1000 && addr < sizeof(rom) && !(addr & 3));
    if (count) {
        assert(addr == last.next);
        if (last.pc == 0x1020) {
            assert(!adjusted && last.insn == 0x30102573 && last.rd == 10 && addr == 0x1024);
            assert(reg(uc, 10) == 0x4014112d && last.value == 0x40941105);
            uint64_t corrected = 0x40941105;
            ok(uc_reg_write(uc, UC_RISCV_REG_X10, &corrected));
            ++adjusted;
        }
        if (last.rd) {
            ++writes;
            assert(reg(uc, last.rd) == last.value);
        }
        if (last.pc == 0x1004) {
            assert(last.insn == 0x6f && addr == 0x1004 && fgetc(trace) == EOF);
            ++finished;
            ok(uc_emu_stop(uc));
            return;
        }
    }
    assert(fread(&last, sizeof(last), 1, trace) == 1);
    U word;
    memcpy(&word, rom+addr, 4);
    assert(last.pc == addr && last.insn == word);
    U op = word & 127;
    U rd = (op == 0x23 || op == 0x63 || op == 0x0f) ? 0 : ((word>>7)&31);
    assert(rd == last.rd && (rd || !last.value));
    U flags = op == 0x63 ? 1+2*branch(uc, word) : op == 0x6f ? 6 : op == 0x67 ? 10 : 0;
    assert(last.flags == flags);
    if (op == 0x63) {
        ++cond;
        taken += (flags == 3);
    }
    jumps += (op == 0x6f);
    indirect += (op == 0x67);
    ++count;
}

int main(int argc, char **argv) {
    assert(argc == 4);
    FILE *in = fopen(argv[1], "rb");
    trace = fopen(argv[2], "rb");
    FILE *end = fopen(argv[3], "r");
    assert(in && trace && end && fread(rom, 1, sizeof(rom), in) == sizeof(rom));
    assert(fgetc(in) == EOF && !fclose(in));
    uc_engine *uc;
    uc_hook hook;
    ok(uc_open(UC_ARCH_RISCV, UC_MODE_RISCV32, &uc));
    ok(uc_mem_map(uc, 0, sizeof(rom), UC_PROT_READ | UC_PROT_EXEC));
    ok(uc_mem_map(uc, 0x80000000, 0x20000, UC_PROT_READ | UC_PROT_WRITE));
    ok(uc_mem_write(uc, 0, rom, sizeof(rom)));
    ok(uc_hook_add(uc, &hook, UC_HOOK_CODE, visit, NULL, 1, 0));
    ok(uc_emu_start(uc, 0x1000, 0, 0, 0));
    assert(finished == 1 && adjusted == 1 && reg(uc, 10) == 0x600d0001);
    for (U j = 0; j < 32; ++j) {
        U expected;
        assert(fscanf(end, "%x", &expected) == 1 && expected == reg(uc, j));
    }
    ok(uc_close(uc));
    assert(!fclose(trace) && !fclose(end));
    printf("%u %u %u %u %u %u %u\n", count, writes, adjusted, cond, taken, jumps-1, indirect);
}
