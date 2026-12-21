/* Independent, sequential RV32IM execution checker for the exact RSD images.
 * This is intentionally a subset. Unsupported opcodes and CSRs fail closed.
 * The only CSR instructions accepted are the three in the RSD startup code.
 */
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef NDEBUG
#error Compile with assertions enabled
#endif

typedef uint32_t U;
typedef int32_t S;
enum { BOOT, SETUP, KERNEL, FINISH };
static const U base = 0x80000000u;
static unsigned char rom[65536], ram[0x20000], valid[0x20000];
static U regs[32], pc = 0x1000, low = 0x80020000u, static_end, unknown;
static U count[4], cond[4], jal, jalr, calls, phase, resume, ret;
static U code(U addr, U n) {
    U x = 0;
    memcpy(&x, rom+addr, n);
    return x;
}

static U mem(U addr, U n, int store, U x) {
    assert((addr & (n-1)) == 0);
    if (addr < sizeof(rom)) {
        assert(!store);
        return code(addr, n);
    }
    assert(addr >= base && addr-base <= sizeof(ram)-n);
    assert(addr+n <= static_end || addr >= regs[2]);
    U i = addr-base;
    if (store) {
        memcpy(ram+i, &x, n);
        memset(valid+i, 1, n);
    } else {
        x = 0;
        for (U j = 0; j < n; ++j) {
            if (valid[i+j]) continue;
            /* In libcsv, two widened option loads include one padding byte.
             * The following seqz, srli 4, and AND isolate bit 4 exclusively. */
            assert(n == 4 && j == 3 && addr+j == 0x8001ffb7);
            assert(pc == 0x2190 || pc == 0x1f60);
            ++unknown;
        }
        memcpy(&x, ram+i, n);
    }
    return x;
}

static U sx(U x, U bits) { return (S)(x << (32-bits)) >> (32-bits); }

static U alu(U x, U y, U f, int sub, int mul) {
    if (mul) {
        int overflow = x == 0x80000000 && y == UINT_MAX;
        switch (f) {
        case 0: return x*y;
        case 1: return ((int64_t)(S)x * (S)y) >> 32;
        case 2: return ((int64_t)(S)x * y) >> 32;
        case 3: return ((uint64_t)x * y) >> 32;
        case 4: return !y ? UINT_MAX : overflow ? x : (U)((S)x / (S)y);
        case 5: return !y ? UINT_MAX : x/y;
        case 6: return !y ? x : overflow ? 0 : (U)((S)x % (S)y);
        case 7: return !y ? x : x%y;
        }
    }
    switch (f) {
    case 0: return sub ? x-y : x+y;
    case 1: return x << (y&31);
    case 2: return (S)x < (S)y;
    case 3: return x < y;
    case 4: return x^y;
    case 5: return sub ? (U)((S)x >> (y&31)) : x >> (y&31);
    case 6: return x|y;
    case 7: return x&y;
    }
    abort();
}

static void step(FILE *trace, FILE *phases) {
    U w = code(pc, 4), next = pc+4, rd = (w>>7)&31, f = (w>>12)&7;
    U op = w&127, hi = w>>25, x = regs[(w>>15)&31], y = regs[(w>>20)&31];
    U imm = sx(w>>20, 12), val = 0;
    switch (op) {
    case 0x37: val = w&~4095u; break;
    case 0x17: val = (w&~4095u)+pc; break;
    case 0x6f:
        ++jal;
        val = next;
        next = pc + sx(((w>>31)<<20) | (w&0xff000) | (((w>>20)&1)<<11) |
                       (((w>>21)&1023)<<1), 21);
        break;
    case 0x67:
        assert(!f);
        ++jalr;
        val = next;
        next = (x+imm)&~1u;
        break;
    case 0x63: {
        ++cond[phase];
        assert(f != 2 && f != 3);
        U taken = (f < 2 ? x == y : f < 6 ? (S)x < (S)y : x < y) ^ (f&1);
        if (trace) fprintf(trace, "%u %u\n", pc, taken);
        if (phases) fputc((int)phase, phases);
        if (taken)
            next = pc + sx(((w>>31)<<12) | ((rd&1)<<11) | ((hi&63)<<5) | (rd&30), 13);
        rd = 0;
        break;
    }
    case 0x03: {
        assert(f <= 5 && f != 3);
        U n = 1u << (f&3);
        val = mem(x+imm, n, 0, 0);
        if (f < 2) val = sx(val, n*8);
        break;
    }
    case 0x23:
        assert(f <= 2);
        mem(x + sx((hi<<5)|rd, 12), 1u<<f, 1, y);
        rd = 0;
        break;
    case 0x13:
        assert((f != 1 && f != 5) || !hi || (f == 5 && hi == 32));
        val = alu(x, imm, f, f == 5 && hi == 32, 0);
        break;
    case 0x33:
        assert(hi <= 1 || (hi == 32 && (f == 0 || f == 5)));
        val = alu(x, y, f, hi == 32, hi == 1);
        break;
    case 0x0f: assert(w == 0x0ff0000f); break;
    case 0x73:
        assert(w == 0x30551073 || w == 0x30102573 || w == 0x30052073);
        if (w == 0x30102573) val = 0x40001120; /* only misa.F is consumed */
        break;
    default: fprintf(stderr, "Unsupported %08x at %08x\n", w, pc); abort();
    }
    if (rd) regs[rd] = val;
    if (regs[2] && regs[2] < low) low = regs[2];
    pc = next;
}

int main(int argc, char **argv) {
    assert(argc == 8 || argc == 9);
    U one = 1;
    assert(*(unsigned char *)&one == 1);
    FILE *f = fopen(argv[1], "rb");
    assert(f && fread(rom, 1, sizeof(rom), f) == sizeof(rom) && fgetc(f) == EOF);
    fclose(f);
    FILE *trace = strcmp(argv[2], "-") ? fopen(argv[2], "w") : NULL;
    assert(trace || !strcmp(argv[2], "-"));
    FILE *phases = argc == 9 ? fopen(argv[8], "wb") : NULL;
    assert(phases || argc == 8);
    U body = strtoul(argv[3], NULL, 16), k1 = strtoul(argv[4], NULL, 16);
    U k2 = strtoul(argv[5], NULL, 16), limit = strtoul(argv[7], NULL, 10);
    static_end = strtoul(argv[6], NULL, 16);
    memset(ram, 0xa5, sizeof(ram)); /* different from Unicorn's zero-fill */
    for (U n = 1; ; ++n) {
        assert(n <= limit && pc >= 0x1000 && pc < sizeof(rom) && !(pc&3));
        if (pc == body) { assert(!resume); resume = regs[1]; phase = SETUP; }
        if (pc == ret) { phase = SETUP; ret = 0; }
        if (pc == resume) { assert(!ret); phase = FINISH; }
        if (pc == k1 || pc == k2) {
            assert(phase == SETUP);
            ret = regs[1];
            phase = KERNEL;
            ++calls;
        }
        ++count[phase];
        if (pc == 0x1004) break;
        step(trace, phases);
    }
    if (trace) assert(!fclose(trace));
    if (phases) assert(!fclose(phases));
    assert(code(pc, 4) == 0x6f && phase == FINISH && low >= static_end);
    for (int i = 0; i < 32; ++i) printf("%08x ", regs[i]);
    printf("\n");
    for (int i = 0; i < 4; ++i) printf("%u %u ", count[i], cond[i]);
    printf("%u %u %u %u %u\n", jal, jalr, calls, base + (U)sizeof(ram) - low, unknown);
}
