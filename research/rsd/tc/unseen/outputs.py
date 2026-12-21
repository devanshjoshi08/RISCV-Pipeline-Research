"""Read results before the RV32 verifiers and perform separate host-side checks."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import subprocess
import zlib

from PIL import Image
import unicorn
from unicorn import riscv_const as rv
from audit import table


def decode_lz4(block):
    # Independent byte-at-a-time decoder for the emitted raw block format.
    raw = bytearray()
    p = 0

    def length(n):
        nonlocal p
        if n == 15:
            while True:
                v = block[p]
                p += 1
                n += v
                if v < 255:
                    break
        return n

    while p < len(block):
        token = block[p]
        p += 1
        size = length(token >> 4)
        raw.extend(block[p:p+size])
        p += size
        if p == len(block):
            return raw
        offset = struct.unpack_from("<H", block, p)[0]
        p += 2
        assert 0 < offset <= len(raw)
        for _ in range(length(token & 15)+4):
            raw.append(raw[-offset])
    raise ValueError("Incomplete LZ4 block")


def json_tokens(doc, result):
    # Construct a second token stream by consuming the actual serialized bytes.
    text = doc.decode("ascii")
    decoder = json.JSONDecoder()
    tokens = []

    def visit(p, key=False):
        value, end = decoder.raw_decode(text, p)
        if isinstance(value, (list, dict)):
            tokens.append((1 if isinstance(value, dict) else 2, p, end, len(value)))
            j = p+1
            for i in range(len(value)):
                if i:
                    assert text[j] == ","
                    j += 1
                if isinstance(value, dict):
                    j = visit(j, key=True)
                    assert text[j] == ":"
                    j += 1
                j = visit(j)
            assert j == end-1
        elif isinstance(value, str):
            tokens.append((4, p+1, end-1, int(key)))
        else:
            tokens.append((8, p, end, 0))
        return end

    assert visit(0) == len(doc)
    assert list(struct.iter_unpack("<4i", result)) == tokens


def http(doc, start, output):
    def span(offset, length):
        assert start <= offset and offset + length <= start + len(doc)
        return doc[offset-start:offset-start+length]

    p = 0
    for i, request in enumerate(doc[:-4].split(b"\r\n\r\n")):
        line, *headers = request.split(b"\r\n")
        method, path, version = line.split(b" ")
        m, u, ml, ul, n, consumed, minor = struct.unpack_from("<7I", output, 156*i)
        assert span(m, ml) == method and span(u, ul) == path
        assert version == f"HTTP/1.{minor}".encode() and len(headers) == n
        assert consumed == len(request)+4
        for j, header in enumerate(headers):
            k, kl, v, vl = struct.unpack_from("<4I", output, 156*i+28+16*j)
            assert span(k, kl) + b": " + span(v, vl) == header
        p += consumed
    assert p == len(doc) and 156*(i+1) == len(output)


def inspect(d, name, ref):
    listing = subprocess.check_output(["riscv64-elf-nm", "-S", d/(name+".elf")], text=True)
    symbols = {row[3]: (int(row[0], 16), int(row[1], 16))
               for row in map(str.split, listing.splitlines()) if len(row) == 4}
    cpu = unicorn.Uc(unicorn.UC_ARCH_RISCV, unicorn.UC_MODE_RISCV32)
    cpu.mem_map(0, 65536)
    cpu.mem_map(0x80000000, 0x40000)
    cpu.mem_write(0, (d/(name+".rom")).read_bytes())

    def run(pc):
        cpu.emu_start(cpu.reg_read(rv.UC_RISCV_REG_PC) or 0x1000, pc, count=3_000_000)
        assert cpu.reg_read(rv.UC_RISCV_REG_PC) == pc

    def read(sym):
        return bytes(cpu.mem_read(*symbols[sym]))

    run(symbols["benchmark_body"][0])
    resume = cpu.reg_read(rv.UC_RISCV_REG_RA)
    packed = b""
    if name == "lz4":
        run(symbols["LZ4_decompress_safe"][0])
        packed = read("packed")[:cpu.reg_read(rv.UC_RISCV_REG_A2)]
    run(resume)
    out = read(ref["corrupt_symbol"])
    data = read("input_data") if "input_data" in symbols else b""
    if name == "lift":
        assert int.from_bytes(out, "little") == 4005888
    elif name == "g723_enc":
        assert sum(struct.unpack("<256I", out)) == 24284
    elif name == "isqrt":
        assert int.from_bytes(out, "little") == sum(math.isqrt(i) for i in [*range(1, 1001), 0x3fed0169])
    elif name == "anagram":
        assert out.startswith(b"duke yip arm")
    elif name == "sudoku":
        assert all(x == ord(".") or x == y for x, y in zip(data, out, strict=True))
        for i in range(9):
            assert sorted(out[9*i:9*i+9]) == sorted(b"123456789") == sorted(out[i::9])
            j = (i//3)*27+i%3*3
            assert sorted(out[j+a*9+b] for a in range(3) for b in range(3)) == sorted(b"123456789")
    elif name == "qoi":
        packed = read("packed")[:int.from_bytes(read("encoded_bytes"), "little")]
        with Image.open(io.BytesIO(packed)) as decoded:
            assert decoded.size == (96, 64) and decoded.convert("RGB").tobytes() == data == out
    elif name == "lz4":
        assert decode_lz4(packed) == data == out
    elif name == "puff":
        assert zlib.decompress(data, -15) == out
    elif name == "jsmn":
        json_tokens(data, out)
    elif name == "picohttp":
        http(data, symbols["input_data"][0], out)
    elif name == "libcsv":
        result = bytearray()
        for row in csv.reader(io.StringIO(data.decode("ascii"), newline="")):
            for field in row:
                result.append(len(field))
                result.extend(field.encode("ascii"))
            result.append(255)
        assert result == out
    else:
        raise ValueError(name)

    def digest(buf):
        return hashlib.sha256(buf).hexdigest() if buf else ""

    return dict(program=name, input_bytes=len(data) or "", input_sha256=digest(data),
                output_symbol=ref["corrupt_symbol"], output_bytes=len(out), output_sha256=digest(out),
                compressed_bytes=len(packed) or "", compressed_sha256=digest(packed))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("work", type=Path)
    d = ap.parse_args().work
    rows = [inspect(d, n, r) for n, r in table(d/"reference.csv").items()]
    with (d/"outputs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("Host-side output checks passed for", len(rows), "images.")
