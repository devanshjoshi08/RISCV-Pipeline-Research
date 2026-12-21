"""Validate the route-patched SoomRV key outputs in a disposable Verilator build."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
EXPECTED = {
    "Config": "9a65672ace5ab8f18a4bccf119ce571b78902c3758e98be6bc80de5075055c17",
    "Include": "521fa7ffb8fe67cc0070bddd14d191f1edf201933a529359de57ace5c25016f6",
    "TagePredictor": "356c0785863eab082f06b7f04af08b231cd4c7b0a56776b0852141afd62378cd",
    "TageTable": "863435e85c907aa599f012f9824103cb38cb1a891d69bd81aa4766e99df5a16f",
    "BranchPredictionTable": "913e4a4784d76647c042639993698762269b06f8d8b9024d01b4fbdec66bbb17",
}

WRAPPER = """
module probe(
    input wire [30:0] predPC, writePC,
    input wire [63:0] predHist, writeHist,
    output wire [16:0] readKey[4:0], writeKey[4:0]
);
TagePredictor dut(
    .clk(1'b0), .rst(1'b0),
    .IN_predValid(1'b1), .IN_predAddr(predPC), .IN_predHistory(predHist),
    .IN_writeValid(1'b1), .IN_writeAddr(writePC), .IN_writeHistory(writeHist),
    .IN_writeTageID('0), .IN_writeTaken(1'b0), .IN_writeAltPred(1'b0), .IN_writePred(1'b0),
    .OUT_predTageID(), .OUT_altPred(), .OUT_predTaken()
);
for(genvar i=0;i<5;i++) begin
    assign readKey[i]={dut.predTags[i],dut.predHashes[i]};
    assign writeKey[i]={dut.writeTags[i],dut.writeHashes[i]};
end
endmodule
"""


def prepare(source, work):
    src = source / "src"
    if hashlib.sha256((src/"TagePredictor.sv").read_bytes()).hexdigest() != EXPECTED["TagePredictor"]:
        # Replay the processor build's source transformations before make.
        src = work / "src"
        shutil.copytree(source/"src", src)
        (work/"sim").mkdir()
        for script in ("../../second/encoding/patch.py", "../../second/encoding/patch_short.py",
                       "../../second/core/control.py", "../../second/core/adapter.py", "../route/patch.py"):
            subprocess.run([sys.executable, "-B", HERE/script, work], check=True,
                           cwd=work, stdout=subprocess.DEVNULL)
    texts = {}
    for name, digest in EXPECTED.items():
        data = (src/(name + ".sv")).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest, name
        texts[name] = data.decode()
    config = [s for s in texts["Config"].splitlines() if s.startswith(("`define BP_BASEP_ID_LEN", "`define TAGE_"))]
    types = [s for s in texts["Include"].splitlines() if s.endswith((" BHist_t;", " TageID_t;"))]
    assert len(config) == 6 and len(types) == 2
    rtl = [texts[n] for n in ("BranchPredictionTable", "TageTable", "TagePredictor")]
    (work/"model.sv").write_text("\n".join(config + types + rtl + [WRAPPER]))


def verify(source):
    with tempfile.TemporaryDirectory(prefix="inverse-") as d:
        work = Path(d).resolve()
        prepare(source, work)
        subprocess.run(["verilator", "--cc", "--exe", "--build", "--top-module", "probe",
                        "--threads", "1", "-j", "1", "model.sv", HERE/"probe.cpp"],
                       check=True, cwd=work, stdout=subprocess.DEVNULL)
        for mode in range(7):
            result = subprocess.run(["./obj_dir/Vprobe", f"+window={mode}"], check=True,
                                    cwd=work, stdout=subprocess.PIPE, text=True)
            assert f"WINDOW {mode}" in result.stdout.splitlines()
            print(result.stdout.splitlines()[-1])


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("usage: python3 -B rtl.py SOOMRV_SOURCE_OR_ROUTE_BUILD")
    verify(Path(sys.argv[1]).resolve())
