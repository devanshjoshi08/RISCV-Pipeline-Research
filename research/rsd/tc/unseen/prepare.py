"""Build the TC transfer images in a fresh scratch tree. No predictor invocation."""
import argparse
import csv
import importlib.util
import subprocess as sp
import sys
import tarfile
import traceback
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
RSD = HERE.parents[1]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("shared_builder", RSD/"extended/prepare.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

from fixtures import generate, LIBS

TACLE = {
    "lift": ("app", "lift_checksum"),
    "ammunition": ("sequential", "ammunition_result"),
    "g723_enc": ("sequential", "g723_enc_OUTPUT"),
    "anagram": ("sequential", "anagram_buffer"),
    "isqrt": ("kernel", "isqrt_checksum"),
}
PROGRAMS = list(TACLE) + list(LIBS)
FLAGS = [*base.FLAGS, "-ffunction-sections", "-fdata-sections"]
CC = "riscv64-elf-gcc"


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def fetch(cache, work):
    cache.mkdir(parents=True, exist_ok=True)
    for row in read(HERE/"sources.csv"):
        name, repo, rev, sha = (row[k] for k in ("name", "repo", "commit", "tar_sha256"))
        path = cache/(name+".tgz")
        if not path.exists():
            sp.run(["curl", "-fLsS", "--retry", "3", "-o", path,
                    f"https://codeload.github.com/{repo}/tar.gz/{rev}"], check=True)
        if base.digest(path) != sha:
            raise ValueError(f"Archive hash mismatch for {path}")
        root = repo.split("/")[1]+"-"+rev
        with tarfile.open(path) as src:
            if name == "tacle":
                chosen = [f"bench/{d}/{p}/" for p, (d, _) in TACLE.items()]
            else:
                chosen = next(paths for archive, paths in LIBS.values() if archive == name)
            for member in src:
                rel = Path(member.name).relative_to(root)
                if member.isfile() and any(str(rel).startswith(x) if x.endswith("/") else str(rel) == x
                                           for x in chosen):
                    assert ".." not in rel.parts
                    dest = work/name/rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(src.extractfile(member).read())


class Batch(base.Batch):
    def setup(self, cache):
        fetch(cache, self.work)
        script = (self.test/"rsd-ld.script").read_text()
        script = script.replace("MIN(RSD_ROM_SIZE, 32k)", "RSD_ROM_SIZE")
        script = script.replace("MIN(RSD_RAM_SIZE, 32k)", "MIN(RSD_RAM_SIZE, 96k)")
        for key in ("text", "rodata", "srodata", "data", "sdata", "bss", "sbss"):
            script = script.replace(f"*(.{key})", f"*(.{key} .{key}.*)")
        # Only buffers completely written by a producer before use go here.
        script = script.replace(".comment :", ".scratch (NOLOAD) : { *(.scratch) } > RAM\n    .comment :")
        (self.work/"tc.ld").write_text(script)
        self.cmd(CC, *FLAGS, "-c", "-x", "assembler-with-cpp", self.test/"rsd-crt.s", "-o", "start.o")
        self.cmd(CC, *FLAGS, "-I", HERE/"include", "-c", self.test/"rsd-loader.c", RSD/"workloads/runtime.c")

    def inputs(self, name, scale):
        if name in TACLE:
            folder, symbol = TACLE[name]
            src = Path("tacle/bench")/folder/name
            files = sorted(f for f in (self.work/src).glob("*.c") if f.name != "wcclibm.c")
            self.cmd(CC, *FLAGS, "-Dmain=upstream_main", "-c", *files)
            return SimpleNamespace(symbol=symbol, args=[f.stem+".o" for f in files], inp=None)
        return generate(name, self.work, scale)

    def build(self, name, reps):
        if name in TACLE:
            body = f"""extern void _load(void), {name}_init(void), {name}_main(void);
extern int {name}_return(void);
__attribute__((noinline, noclone)) void benchmark(void) {{
    {name}_init();
    {name}_main();
}}
int verify(void) {{ return {name}_return() == 0; }}
"""
            reset = "if (i) _load();" if name != "isqrt" else ""
        else:
            body = "extern void benchmark(void);\nextern int verify(void);\n"
            reset = ""
        driver = name+"_driver.c"
        (self.work/driver).write_text(body+f"""
volatile unsigned repetitions = {reps};
__attribute__((noinline, noclone)) void benchmark_body(unsigned n) {{
    for (unsigned i = 0; i < n; ++i) {{
        {reset}
        benchmark();
    }}
}}
int main(void) {{
    benchmark_body(repetitions);
    return verify() ? 0x600d0001 : 0;
}}
""")
        self.cmd(CC, *FLAGS, "-I", HERE/"include", "start.o", "rsd-loader.o", driver,
                 *self.fixture.args, "runtime.o", self.libgcc, "-L", self.test, "-T", "tc.ld",
                 "-Wl,--gc-sections", "-Wl,-Map,"+name+".map", "-o", name+".elf")
        self.cmd("riscv64-elf-objcopy", "-O", "binary", name+".elf", name+".bin")
        rom = bytes(4096) + (self.work/(name+".bin")).read_bytes()
        assert len(rom) <= 65536
        (self.work/(name+".rom")).write_bytes(rom.ljust(65536, b"\0"))
        self.cmd("python3", self.proc/"Tools/TestDriver/BinaryToHex.py", name+".rom", name+".hex", "65536")

    def run(self, names, cache):
        seen = {r["program"] for d in ("workloads", "holdout", "extended", "unseen")
                for r in read(RSD/d/"reference.csv")}
        assert len(seen) == 26 and seen.isdisjoint(PROGRAMS)
        assert not any(self.work.iterdir()), "Use a fresh scratch directory"
        self.setup(cache)
        completed, attempts = [], []
        for name in names:
            scale = 1
            while True:
                record = dict(program=name, divisor=scale, single_instructions="", repetitions="",
                              status="FAIL", error="")
                attempts.append(record)
                print("Starting", name, "input divisor", scale, flush=True)
                try:
                    self.fixture = self.inputs(name, scale)
                    symbol = self.fixture.symbol
                    self.build(name, 1)
                    n, _, body, _, _ = self.simulate(name, 1, symbol)
                    reps = 1 if n >= 500000 else min(4, 1 + (500000-n+body-1)//body)
                    while True:
                        record.update(single_instructions=n, repetitions=reps)
                        ref, manifest, branches = self.checked(name, reps, symbol)
                        if ref["instructions"] >= 500000 or reps == 4:
                            break
                        # Some tasks (e.g. Sudoku) share one-time setup.
                        reps += 1
                    manifest.update(divisor=scale, rom_used=(self.work/(name+".bin")).stat().st_size,
                                    elf_sha256=base.digest(self.work/(name+".elf")),
                                    fixture_sha256=base.digest(self.fixture.inp) if self.fixture.inp else "")
                    completed.append((ref, manifest, branches))
                    record["status"] = "PASS"
                    print(name, manifest, flush=True)
                    for fn, rows in zip(("reference", "manifest", "branches"), zip(*completed)):
                        base.write_csv(self.work/(fn+".csv"), rows)
                    break
                except Exception as exc:
                    record["error"] = repr(exc)
                    limit = isinstance(exc, AssertionError) and exc.args == ((name, 3000000),)
                    if limit:
                        print(f"{name} exceeded the 3M instruction cap", flush=True)
                        record["status"] = "LIMIT"
                        if name in LIBS and name != "sudoku" and scale < 32:
                            scale *= 2
                            continue
                    else:
                        traceback.print_exc()
                    break
                finally:
                    base.write_csv(self.work/"attempts.csv", attempts)
        if names == PROGRAMS and [r["program"] for r in attempts if r["status"] == "LIMIT"] != ["ammunition"]:
            raise SystemExit("Observed limits changed from the frozen batch. See attempts.csv.")
        if any(r["status"] == "FAIL" for r in attempts):
            raise SystemExit("See attempts.csv for failures")
        print(f"{len(completed)} of {len(names)} validated. See attempts.csv for limits.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without Python -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("processor", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--only", nargs="+", choices=PROGRAMS)
    a = parser.parse_args()
    Batch(a.processor, a.work).run(a.only or PROGRAMS, a.cache or a.work.resolve().parent/"archives")
