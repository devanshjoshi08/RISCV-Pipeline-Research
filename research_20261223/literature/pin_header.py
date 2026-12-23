"""Verify the Intel64 register IDs directly from official Pin distribution headers.

Run from any directory with Python 3, curl and clang++. Data stays in memory.
Only a whitelisted enum is compiled to LLVM constants. No kit tools are run.
"""
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = "https://software.intel.com/sites/landingpage/pintool/downloads/"
EXTRA = ("RFLAGS", "RIP", "EFLAGS", "EIP", "XMM0", "YMM0", "ZMM0",
         "MACHINE_LAST", "APPLICATION_LAST")


def download(row):
    """Read the one pinned member without unpacking an archive to disk."""
    kit = row["kit"]
    data = subprocess.check_output(["curl", "-fsSL", "--max-time", "120",
                                    ROOT + kit + ".tar.gz"])
    assert hashlib.sha256(data).hexdigest() == row["archive_sha256"]
    with tarfile.open(fileobj=io.BytesIO(data), mode="r|gz") as archive:
        for item in archive:
            if item.name == kit + "/source/include/pin/gen/reg_ia32.PH":
                assert item.isfile()
                h = archive.extractfile(item).read()
                assert hashlib.sha256(h).hexdigest() == row["header_sha256"]
                return h.decode()
    raise ValueError(kit)


def enum_constants(header, names):
    header = re.sub(r"/\*.*?\*/|//[^\n]*", "", header, flags=re.S)
    text = header[header.index("REG_INVALID_ ="):]
    text = text[:text.index(",", text.index("REG_APPLICATION_LAST =")) + 1]
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s in ("#if defined(TARGET_IA32E)", "#else", "#endif"):
            continue
        assert re.fullmatch(r"REG_\w+\s*(?:=\s*(?:REG_\w+|[0-9]+))?,", s), s
    assert all(re.fullmatch(r"[A-Z0-9_]+", s) for s in names)
    source = "enum {\n" + text + "\n};\nint ids[] = {"
    source += ",".join("REG_" + n for n in names) + "};\n"
    ir = subprocess.check_output(["clang++", "-S", "-emit-llvm", "-std=c++17",
                                  "-DTARGET_IA32E", "-x", "c++", "-", "-o", "-"],
                                 input=source, text=True)
    line, = [s for s in ir.splitlines() if s.startswith("@ids = ")]
    ids = list(map(int, re.findall(r"i32 (\d+)", line)))
    assert len(ids) == len(names)
    return dict(zip(names, ids))


def main():
    gprs = list(csv.DictReader((HERE / "../interactions/aliases/gpr.csv").open()))
    assert len(gprs) == 68
    names = [x["name"] for x in gprs] + list(EXTRA)
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow(("kit", "same_id", "shifted_16", "RSP", "RAX", "EAX", "R15D", *EXTRA))
    for row in csv.DictReader((HERE / "pin_kits.csv").open()):
        fields = enum_constants(download(row), names)
        diff = [fields[x["name"]] - int(x["id"]) for x in gprs]
        assert all(v in (0, 16) for v in diff)
        output.writerow((row["kit"], diff.count(0), diff.count(16),
                         *(fields[n] for n in ("RSP", "RAX", "EAX", "R15D", *EXTRA))))


if __name__ == "__main__":
    main()
