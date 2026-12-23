"""Narrow independent test of repeated GMS flag-producing comparisons.

Only one constant-PC region with matching register vectors is included.
The trace has no opcode or bytes, so the inference requires stable code,
a single ordered thread and deterministic flags from the named operands.
"""
import csv
import gzip
import hashlib
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
REC = struct.Struct("<Q8B6Q")
BASE = 0x559CD83DF000
SITES = (0x965, 0x96A, 0x97D)
# All known GPR aliases for AX and DX, including higher halves.
ALIAS = {10: "RAX", 56: "EAX", 29: "AX", 27: "AL", 28: "AH",
         8: "RDX", 54: "EDX", 35: "DX", 33: "DL", 34: "DH"}


def main():
    with open(ROOT / "inputs/Graph_prefix.csv") as inp:
        item, = [r for r in csv.DictReader(inp)
                 if r["name"] == "GMS-gms.triangle_count.soc"]
    path = ROOT / "scratch/traces/Graph" / item["path"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
    with gzip.open(path, "rb") as inp:
        data = inp.read(1_000_000 * REC.size)
    assert len(data) == REC.size * 1_000_000
    state = {}
    rows = {k: [0] * 8 for k in SITES}
    writes = 0
    recent = None
    for n, rec in enumerate(REC.iter_unpack(data)):
        ip = rec[0] - BASE
        if not 0x958 <= ip <= 0x99E:
            state.clear()
            continue
        if ip in SITES:
            # Flags-only output from DX and AX. The following conditional
            # branch is three bytes after this instruction and reads flags.
            assert rec[1:9] == (0, 0, 25, 0, 35, 29, 0, 0) and not any(rec[9:])
            b = REC.unpack_from(data, (n + 1) * REC.size)
            assert b[0] == rec[0] + 3 and b[1] and b[3:9] == (26, 0, 26, 25, 0, 0)
            assert b[2] in (0, 1) and not any(b[9:])
            r = rows[ip]
            r[0] += 1
            if ip in state:
                label, prior_count = state[ip]
                r[1] += 1
                if label != b[2]:
                    r[2] += 1
                    k = writes - prior_count
                    r[3] += k == 0
                    r[4] += k == 1
                    if k == 1:
                        producer, dst, load = recent
                        r[5] += load and dst == 56
                        r[6] += load and dst == 54
                        r[7] += load and dst in (56, 54) and producer == n - 1
            state[ip] = b[2], writes
        for dst in rec[3:5]:
            if dst in ALIAS:
                writes += 1
                recent = n, dst, bool(rec[11])
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("compare_pc", "observed", "repeat", "flip", "unchanged_input_flip",
                  "one_writer_flip", "eax_load", "edx_load", "adjacent_alias_load"))
    for ip, values in rows.items():
        out.writerow((hex(BASE + ip), *values))


if __name__ == "__main__":
    main()
