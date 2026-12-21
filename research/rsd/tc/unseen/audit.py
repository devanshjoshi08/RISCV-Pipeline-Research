"""Reconstruct ELF loads and cross-check execution independently of Unicorn."""
import argparse
import csv
import hashlib
from pathlib import Path
import struct
import subprocess as sp
import tempfile

HERE = Path(__file__).resolve().parent
KERNELS = {
    "sudoku": ("sd_solve",),
    "lz4": ("LZ4_compress_default", "LZ4_decompress_safe"),
    "qoi": ("qoi_encode", "qoi_decode"),
    "puff": ("puff",),
    "jsmn": ("jsmn_parse",),
    "picohttp": ("phr_parse_request",),
    "libcsv": ("csv_parse", "csv_fini"),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    index = {r["program"]: r for r in rows}
    assert len(index) == len(rows)
    return index


def check_elf(d, name):
    path = d/(name+".elf")
    data = path.read_bytes()
    ident, kind, machine, version, start, offset, _, flags, _, size, n, *_ = struct.unpack_from(
        "<16sHHIIIIIHHHHHH", data)
    assert ident[:7] == b"\x7fELF\x01\x01\x01" and kind == 2 and machine == 243 and version == 1
    assert start == 0x1000 and not flags and size == 32
    rom = bytearray(65536)
    end = 0x1000
    ram_end = 0x80000000
    for i in range(n):
        t, pos, va, pa, disk, mem, perm, _ = struct.unpack_from("<8I", data, offset+i*size)
        if t != 1:
            continue
        assert disk <= mem and pos+disk <= len(data)
        if disk:
            assert end <= pa and pa+disk <= len(rom)
            end = pa+disk
            rom[pa:end] = data[pos:pos+disk]
        if va >= 0x80000000:
            assert perm == 6 and ram_end <= va and va+mem <= 0x80018000
            ram_end = va+mem
        else:
            assert va == pa and mem == disk and perm == 5
    assert rom == (d/(name+".rom")).read_bytes()
    assert rom[0x1000:end] == (d/(name+".bin")).read_bytes()
    words = (d/(name+".hex")).read_text().splitlines()
    assert len(words) == 4096 and all(len(w) == 32 for w in words)
    assert b"".join(bytes.fromhex(w)[::-1] for w in words) == rom
    return ram_end


def symbols(path):
    lines = sp.check_output(["riscv64-elf-nm", path], text=True).splitlines()
    return {sym: address for address, _, sym in map(str.split, lines)}


def run(d, exe, name, trace, limit, regions=None):
    ram_end = check_elf(d, name)
    sym = symbols(d/(name+".elf"))
    kernels = KERNELS.get(name, (name+"_main",))
    args = [sym[k] for k in kernels]
    if len(args) == 1:
        args.append("0")
    command = [exe, d/(name+".rom"), trace, sym["benchmark_body"], *args, hex(ram_end), str(limit)]
    if regions:
        regions.mkdir(parents=True, exist_ok=True)
        command.append(regions/(name+".phase"))
    out = sp.check_output(command, text=True)
    regs, counts = out.strip().splitlines()
    boot, bc, setup, sc, kernel, kc, finish, fc, jal, jalr, calls, depth, unknown = map(int, counts.split())
    row = dict(program=name, instructions=boot+setup+kernel+finish, conditional=bc+sc+kc+fc,
               boot=boot, setup_and_driver=setup, kernel=kernel, finish=finish,
               boot_cond=bc, setup_and_driver_cond=sc, kernel_cond=kc, finish_cond=fc,
               kernel_calls=calls, jal_before_goal=jal, jalr_before_goal=jalr,
               static_ram=ram_end-0x80000000, max_stack=depth, never_written_bytes_read=unknown)
    assert len(regs.split()) == 32 and regs.split()[10] == "600d0001"
    if regions:
        data = command[-1].read_bytes()
        assert [data.count(i) for i in range(4)] == [bc, sc, kc, fc] and len(data) == row["conditional"]
    return row, regs.strip()


def check(d, exe, trace, name, m, r, b, regions):
    assert sha(d/(name+".elf")) == m["elf_sha256"]
    assert sha(d/(name+".hex")) == m["hex_sha256"] == b["sha256"]
    if m["fixture_sha256"]:
        assert sha(d/(name+"_input.h")) == m["fixture_sha256"]
    assert r["corrupt_a0"] == "00000000" and r["a0"] == "600d0001"
    row, regs = run(d, exe, name, trace, 3000000, regions)
    assert regs == r["x0_through_x31"] and regs.split()+["00001004"] == (d/(name+".regs")).read_text().split()
    for key in ("instructions", "conditional", "jal_before_goal", "jalr_before_goal"):
        assert row[key] == int(b[key]), (name, key, row[key], b[key])
    assert row["instructions"] == int(m["instructions"]) == int(r["instructions"])
    assert row["setup_and_driver"]+row["kernel"] == int(m["body_instructions"]) == int(r["body_instructions"])
    assert row["setup_and_driver_cond"]+row["kernel_cond"] == int(m["conditional_branches"])
    per = 128//int(m["divisor"]) if name == "picohttp" else len(KERNELS.get(name, ("",)))
    assert row["kernel_calls"] == int(m["repetitions"])*per
    assert row["conditional"] == trace.read_bytes().count(b"\n")
    assert row["never_written_bytes_read"] == (1174 if name == "libcsv" else 0)
    if name == "libcsv":
        image = (d/"libcsv.rom").read_bytes()
        assert struct.unpack_from("<4I", image, 0x1f60) == (0x01cd2603, 0x0015b513, 0x00465613, 0x00a67633)
        assert struct.unpack_from("<4I", image, 0x2190) == (0x01cd2783, 0x0015b613, 0x0047d793, 0x00c7f7b3)
    row["pc_outcome_sha256"] = sha(trace)
    return row


def compile_checker(dest):
    sp.run(["cc", "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror", HERE/"rv32.c", "-o", dest],
           check=True)


def main():
    if not __debug__:
        raise RuntimeError("Run without Python -O")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("work", type=Path)
    ap.add_argument("--regions", type=Path, help="Save one byte per conditional with the execution phase")
    args = ap.parse_args()
    d = args.work
    m, r, b = [table(d/(n+".csv")) for n in ("manifest", "reference", "branches")]
    assert m.keys() == r.keys() == b.keys()
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp)/"rv32"
        compile_checker(exe)
        for name in m:
            row = check(d, exe, Path(tmp)/"trace", name, m[name], r[name], b[name], args.regions)
            print(name, row["instructions"], row["kernel"], row["never_written_bytes_read"], flush=True)
            rows.append(row)
    with (d/"audit.csv").open("w", newline="") as out:
        w = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
