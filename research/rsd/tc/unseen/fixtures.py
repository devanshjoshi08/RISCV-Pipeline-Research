"""Deterministic input data, oracle tables and freestanding library configuration."""
import csv
import io
import json
from pathlib import Path
from types import SimpleNamespace
import zlib

HERE = Path(__file__).resolve().parent

LIBS = {
    'sudoku': ('plb', ['sudoku/sudoku_v1.c', 'sudoku/sudoku.txt']),
    'qoi': ('qoi', ['qoi.h']),
    'lz4': ('lz4', ['lib/lz4.h', 'lib/lz4.c']),
    'puff': ('zlib', ['contrib/puff/puff.h', 'contrib/puff/puff.c']),
    'jsmn': ('jsmn', ['jsmn.h']),
    'picohttp': ('picohttpparser', ['picohttpparser.h', 'picohttpparser.c']),
    'libcsv': ('libcsv', ['csv.h', 'libcsv.c']),
}


def array(name, seq, ctype="unsigned char"):
    parts = [",".join(map(str, seq[i:i+32])) for i in range(0, len(seq), 32)]
    return f"static const {ctype} {name}[] = {{\n" + ",\n".join(parts) + "\n};\n"


def document(n):
    """Emit JSON and record the independent syntax tree during serialization."""
    data, tokens = bytearray(), []
    def write(v, key=False):
        start = len(data)
        item = [0, start, None, int(key)]
        tokens.append(item)
        if isinstance(v, (list, dict)):
            obj = isinstance(v, dict)
            item[0], item[3] = (1 if obj else 2), len(v)
            data.extend(b"{" if obj else b"[")
            for i, x in enumerate(v):
                if i:
                    data.extend(b",")
                if obj:
                    write(x, True)
                    data.extend(b":")
                    x = v[x]
                write(x)
            data.extend(b"}" if obj else b"]")
        else:
            item[0] = 4 if isinstance(v, str) else 8
            data.extend(json.dumps(v).encode("ascii"))
        item[2] = len(data)
        if item[0] == 4:
            item[1] += 1
            item[2] -= 1
    records = []
    for i in range(n):
        row = dict(station=i+3, city=["Zürich", 'Lake "A"', "A/B", "Point\tNorth"][i%4],
                   ok=i%7 != 3, levels=[(i*97+3*j) % 401 - 19 for j in range(1+i%5)])
        if i%3:
            row["notes"] = None if i%2 else dict(i=i, line="a\nb")
        records.append(row)
    write(records)
    assert json.loads(data) == records
    metadata = "static const unsigned short expected[][4] = {\n" + "".join(
        "{%d,%d,%d,%d},\n" % tuple(row) for row in tokens) + "};\n"
    return data, metadata


def requests(n):
    buf, spans = bytearray(), []
    def field(s):
        spans.extend([len(buf), len(s)])
        buf.extend(s.encode("ascii"))
    for i in range(n):
        start, index = len(buf), len(spans)
        minor = int(i%5 != 1)
        headers = [("Host", f"edge{i%11}.example.org"), ("Accept", "application/json"),
                   ("X-Trace", f"op-{i*1253:08d}")]
        if i%3:
            headers.append(("Connection", "keep-alive"))
        if i%4:
            headers.append(("User-Agent", f"sensor/{i%8}.{i%5}"))
        if i%2:
            headers.append(("Content-Length", "0"))
        spans.extend([0, minor, len(headers)])
        field(("GET", "POST", "HEAD", "PUT")[i%4])
        buf.extend(b" ")
        field(f"/v{i%3}/items/{i*9}?page={i%7}")
        buf.extend(f" HTTP/1.{minor}\r\n".encode("ascii"))
        for k, v in headers:
            field(k)
            buf.extend(b": ")
            field(v)
            buf.extend(b"\r\n")
        buf.extend(b"\r\n")
        spans[index] = len(buf) - start
    assert max(spans) < 65536
    return buf, f"#define REQUESTS {n}\n" + array("expected", spans, "unsigned short")


def rows(n):
    buf, expected, values = io.StringIO(newline=""), bytearray(), []
    writer = csv.writer(buf, lineterminator="\r\n")
    for i in range(n):
        row = [str(i*41), ["north", "west,field", "R&D", 'unit "A"'][i%4],
               str(i*i % 223), ("" if i%3 == 0 else f"log-{i:05}"),
               ["green", "gray", "red", "two\nlines", "a,b,c", '"hi"'][i%6]]
        values.append(row)
        writer.writerow(row)
        for text in row:
            expected.append(len(text))
            expected.extend(text.encode("ascii"))
        expected.append(255)
    assert list(csv.reader(io.StringIO(buf.getvalue(), newline=""))) == values
    return buf.getvalue().encode("ascii"), f"#define ROWS {n}\n" + array("expected", expected)


def generate(name, work, scale):
    suffix = ""
    opts = []
    if name == "sudoku":
        data = (work/"plb/sudoku/sudoku.txt").read_bytes()[:81]
        assert len(data) == 81 and set(data) <= set(b".123456789")
    elif name == "qoi":
        w, h = 96, 64//scale
        pixels = []
        for y in range(h):
            for x in range(w):
                if y%24 < 8:
                    rgb = (x + y, 2*x, x + 2*y)
                elif y%24 < 16:
                    rgb = (x//8*21, (y//4*29)%256, 200)
                else:
                    rgb = (x*y % 251, (x*x + y) % 256, (7*x - y) % 256)
                pixels.extend(rgb)
        data = bytes(pixels)
        suffix = f"#define WIDTH {w}\n#define HEIGHT {h}\n"
    elif name == "lz4":
        n = 16384//scale
        data = "".join(f"{i:06} node={i%11} class={i%3} queue={i*i%139} tx={i*47%313} id={i%91}\n"
                       for i in range(500)).encode("ascii")[:n]
        assert len(data) == n
        opts = ["-DLZ4_FREESTANDING=1", "-DLZ4_memcpy=__builtin_memcpy",
                "-DLZ4_memmove=__builtin_memmove", "-DLZ4_memset=__builtin_memset", "lz4/lib/lz4.c"]
    elif name == "puff":
        plain = "".join(f"Road {i%17} from tile {i%79} to {(i*3)%223} costs {i*i%101} ticks.\n"
                        for i in range(230//scale)).encode("ascii")
        encoder = zlib.compressobj(6, wbits=-15)
        data = encoder.compress(plain) + encoder.flush()
        assert zlib.decompress(data, wbits=-15) == plain
        suffix = array("expected", plain)
        opts = ["zlib/contrib/puff/puff.c"]
    elif name == "jsmn":
        data, suffix = document(96//scale)
        opts = ["-DJSMN_STRICT"]
    elif name == "picohttp":
        data, suffix = requests(128//scale)
        opts = ["picohttpparser/picohttpparser.c"]
    elif name == "libcsv":
        data, suffix = rows(320//scale)
        opts = ["libcsv/libcsv.c"]
    else:
        raise KeyError(name)
    header = work/(name+"_input.h")
    header.write_text(array("input_data", data)+suffix)
    return SimpleNamespace(symbol="result", args=[HERE/"drivers"/(name+".c"), *opts], inp=header)
