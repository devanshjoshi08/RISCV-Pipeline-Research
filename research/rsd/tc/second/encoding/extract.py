"""Generate an isolated combinational SoomRV slice in a fresh scratch directory."""
from pathlib import Path
from hashlib import sha256
import re,shutil,subprocess,sys

here=Path(__file__).resolve().parent
original=Path(sys.argv[1]).resolve()
dst=Path('slice/src')
dst.mkdir(parents=True,exist_ok=True)
for key,f in [
 ('9780695ab6ba3b67570b490f7843f69e8425cb5b6064479de4b11bfb8713659a','BranchPredictor'),
 ('13acca87d670c5efa2b2deb2d116725b2a1904375326e3afe3d22901ce9fd607','TagePredictor'),
 ('521fa7ffb8fe67cc0070bddd14d191f1edf201933a529359de57ace5c25016f6','Include'),
 ('1bcafabb5508fcf1600c00611a700ef294ce85f721c1914fae0d76f26fb80e7b','Config')]:
    path=original/'src'/(f+'.sv')
    assert sha256(path.read_bytes()).hexdigest()==key,f
    shutil.copyfile(path,dst/path.name)
for script in ['patch.py','patch_short.py','../core/control.py']:
    subprocess.run([sys.executable,'-B',str(here/script),'slice'],check=True)
b=(dst/'BranchPredictor.sv').read_text()
t=(dst/'TagePredictor.sv').read_text()

def section(source,a,b):
    start=source.index(a)
    return source[start:source.index(b,start)]

body=section(b,'BHist_t recHistory;', 'RetStackIdx_t recRIdx;')+section(b,'BHist_t lookupHistory;', 'logic updFIFO_deq;')
assert body.count('tc_step64(')==5
for field,idx in [('recovery.valid','0'),('bpFileRData.predTaken','2'),('bpFileRData.predOffs','13:11'),
                  ('bpFileRData.pred','1'),('bpFileRData.isRegularBranch','3'),('OUT_predBr.valid','4'),
                  ('OUT_predBr.btype == BT_BRANCH','5'),('OUT_predBr.dirOnly','6'),('OUT_predBr.taken','7'),
                  ('recovery.histAct','10:8'),('recovery.fetchOffs','16:14'),('bpUpdateActive.fetchOffs','19:17')]:
    assert field in body
    body=body.replace(field,'ctl['+idx+']')
body=body.replace('bpFileRData.history','saved')
banks=section(t,'wire [63:0] tc_pred_view','reg[7:0] random;')
# Statically unroll the native per-iteration automatic width expression.
init='integer hist_bits = (BASE * (FACTOR ** i));'
assert banks.count(init)==1 and banks.count('% hist_bits')==2
banks=banks.replace(init,'').replace('% hist_bits','% (BASE * (FACTOR ** i))')
header="""module cone #(parameter integer MODE=0)(
    input wire [63:0] history,saved,
    input wire [30:0] IN_predAddr, IN_writeAddr,
    input wire [19:0] ctl,
    output wire [63:0] updated,
    output wire [84:0] read_keys, write_keys);
    localparam NUM_STAGES=6, BASE=4, FACTOR=2, HASH_SIZE=8, TAG_SIZE=9;
    localparam [2:0] HIST_APPEND_0=1,HIST_APPEND_1=2,HIST_WRITE_0=3,HIST_WRITE_1=4;
    localparam tc_p12_enabled = (MODE==1 || MODE==2);
    localparam tc_short_enabled = (MODE==2 || MODE==3);
    localparam tc_local = (MODE==3);
    typedef logic [63:0] BHist_t;
"""
connect="""assign updated = lookupHistory;
wire [63:0] IN_predHistory = lookupHistory;
wire [63:0] IN_writeHistory = updHistory;
"""
footer="""for(genvar i=0;i<5;i=i+1) begin : key
    assign read_keys[17*i+:17]={predTags[i],predHashes[i]};
    assign write_keys[17*i+:17]={writeTags[i],writeHashes[i]};
end
endmodule
"""
terms=[header,(here/'append.svh').read_text(),(here/'project.svh').read_text(),body,connect,banks,footer]
license=''.join('// '+line+'\n' for line in (original/'LICENSE').read_text().splitlines())
Path('cone.sv').write_text(license+'\n'.join(terms).replace('always_comb','always @*'))

# Icarus 13 asserts on indexed vector XOR-compound assignment in a loop.
# Lower exactly those four xor-equals statements for this simulator.
sim,k=re.subn(r'^(\s*)(\S+\[j % \w+\]) \^= (.*);$',r'\1\2 = \2 ^ \3;',Path('cone.sv').read_text(),flags=re.M)
assert k==4
Path('simcone.sv').write_text(sim)
