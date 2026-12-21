/* RV32IM trace writer adapted from ../../unseen/rv32.c for SoomRV reset.
 * RAM is zero-filled to match the simulation. Every step emits six words.
 * Startup only consumes misa.F. Other CSR state never affects these tests.
 * This is intentionally a subset. Unsupported opcodes and CSRs fail closed.
 * Only mtvec write and misa read in the startup path are accepted.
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
static const U base = 0x80000000u;
static unsigned char rom[65536], ram[0x20000], valid[0x20000];
static U regs[32], pc = 0x1000, unknown;
static U cond, jal, jalr;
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
    U i = addr-base;
    if (store) {
        memcpy(ram+i, &x, n);
        memset(valid+i, 1, n);
    } else {
        x = 0;
        for (U j = 0; j < n; ++j) {
            if (valid[i+j]) continue;
            /* Two libcsv loads include a padding byte. */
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

static void step(FILE *out) {
    U flags = 0;
    U w = code(pc, 4), next = pc+4, rd = (w>>7)&31, f = (w>>12)&7;
    U op = w&127, hi = w>>25, x = regs[(w>>15)&31], y = regs[(w>>20)&31];
    U imm = sx(w>>20, 12), val = 0;
    switch (op) {
    case 0x37: val = w&~4095u; break;
    case 0x17: val = (w&~4095u)+pc; break;
    case 0x6f:
        ++jal; flags = 6;
        val = next;
        next = pc + sx(((w>>31)<<20) | (w&0xff000) | (((w>>20)&1)<<11) |
                       (((w>>21)&1023)<<1), 21);
        break;
    case 0x67:
        assert(!f);
        ++jalr; flags = 10;
        val = next;
        next = (x+imm)&~1u;
        break;
    case 0x63: {
        ++cond;
        assert(f != 2 && f != 3);
        U taken = (f < 2 ? x == y : f < 6 ? (S)x < (S)y : x < y) ^ (f&1);
        flags = 1 | (taken << 1);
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
        assert((pc == 0x101c && w == 0x30551073) || (pc == 0x1020 && w == 0x30102573));
        if (w == 0x30102573) val = 0x40941105; /* SoomRV reset, no F extension */
        break;
    default: fprintf(stderr, "Unsupported %08x at %08x\n", w, pc); abort();
    }
    U row[6] = { pc, w, next, rd, rd ? val : 0, flags };
    assert(fwrite(row, sizeof(row), 1, out) == 1);
    if (rd) regs[rd] = val;
    pc = next;
}

int main(int argc, char **argv) {
    assert(argc == 4);
    U one = 1;
    assert(*(unsigned char *)&one == 1);
    FILE *in = fopen(argv[1], "rb");
    assert(in && fread(rom, 1, sizeof(rom), in) == sizeof(rom) && fgetc(in) == EOF);
    fclose(in);
    FILE *out = fopen(argv[2], "wb");
    assert(out);
    U limit = strtoul(argv[3], NULL, 10), n = 0;
    for (;;) {
        assert(++n <= limit && pc >= 0x1000 && pc < sizeof(rom) && !(pc&3));
        int final = pc == 0x1004;
        step(out);
        if (final) break;
    }
    assert(!fclose(out));
    assert(pc == 0x1004 && code(pc, 4) == 0x6f && regs[10] == 0x600d0001);
    for (int i = 0; i < 32; ++i) printf("%08x ", regs[i]);
    printf("\n%u %u %u %u %u\n", n, cond, jal-1, jalr, unknown);
}
