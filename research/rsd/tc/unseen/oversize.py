"""Characterize only the excluded full-length TACLeBench case outside the 3M limit."""
import argparse
import csv
from pathlib import Path
import tempfile

import unicorn
from unicorn import riscv_const as rv
import audit


def emulate(d, corrupt, limit):
    symbols = {s: int(v, 16) for s, v in audit.symbols(d/"ammunition.elf").items()}
    cpu = unicorn.Uc(unicorn.UC_ARCH_RISCV, unicorn.UC_MODE_RISCV32)
    cpu.mem_map(0, 65536)
    cpu.mem_map(0x80000000, 0x40000)
    cpu.mem_write(0, (d/"ammunition.rom").read_bytes())

    def advance(start, stop):
        cpu.emu_start(start, stop, count=limit)
        assert cpu.reg_read(rv.UC_RISCV_REG_PC) == stop

    entry = symbols["benchmark_body"]
    advance(0x1000, entry)
    assert cpu.reg_read(rv.UC_RISCV_REG_A0) == 1
    ret = cpu.reg_read(rv.UC_RISCV_REG_RA)
    advance(entry, ret)
    target = symbols["ammunition_result"]
    assert cpu.mem_read(target, 4) == bytes(4)
    if corrupt:
        cpu.mem_write(target, b"\x01")
    advance(ret, 0x1004)
    return " ".join(f"{cpu.reg_read(getattr(rv, f'UC_RISCV_REG_X{i}')):08x}" for i in range(32))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("work", type=Path)
    d = ap.parse_args().work
    limit = 200_000_000
    assert audit.table(d/"attempts.csv")["ammunition"]["status"] == "LIMIT"
    assert "ammunition" not in audit.table(d/"reference.csv")
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp)/"rv32"
        audit.compile_checker(exe)
        row, regs = audit.run(d, exe, "ammunition", "-", limit)
    assert 3_000_000 < row["instructions"] <= limit
    assert emulate(d, False, limit) == regs
    failed = emulate(d, True, limit)
    assert failed.split()[10] == "00000000"
    row.update(a0=regs.split()[10], corrupt_a0=failed.split()[10],
               hex_sha256=audit.sha(d/"ammunition.hex"), elf_sha256=audit.sha(d/"ammunition.elf"),
               x0_through_x31=regs)
    with (d/"excluded.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, list(row), lineterminator="\n")
        writer.writeheader()
        writer.writerow(row)
    print("Excluded full-length case", row["instructions"], row["conditional"])
