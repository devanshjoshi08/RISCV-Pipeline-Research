"""Materialize the frozen loop lookup and the actual prediction and training gate fragment."""
import ast
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
LOOP=HERE.parent/'loop'
RTL=(LOOP/'trip.sv').read_text()
PATCH=(LOOP/'patch.py').read_text()
FROZEN={'trip.sv':'2a8233efc84c468ad081c4379f4742b2c5bcfabac6f6cf451a0b286c898a60ac',
        'patch.py':'ef8eb5388463b025c1d33fad4c18a7c241446bccf2373497865e89f94738fd18'}
def check():
    for name,digest in FROZEN.items():
        assert sha256((LOOP/name).read_bytes()).hexdigest()==digest,name
def cone():
    # Keep the exact combinational RTL, exposing the pre-edge state as ports.
    text=RTL[RTL.index('    typedef struct'):RTL.index('    always_ff')]
    text=text.replace('    logic [1:0] rr;',"""
    for (genvar j=0;j<32;j++) begin
        assign pending[j]=Pending'(queue[17*j+:17]);
        for (genvar k=0;k<3;k++)
            assign entries[j][k]=Entry'(tableBits[(32*k+j)*36+:36]);
    end""")
    text=text.replace('    wire [4:0] setWr = idx(trainKey);','')
    text=text.replace('    logic live, opinion;', '')
    return """module Lookup(
    input wire [3455:0] tableBits, input wire [543:0] queue,
    input wire [14:0] lookupKey,saveKey,
    input wire [4:0] saveId,
    input wire save,regular,savedDirection,full,
    output logic live,opinion
);
"""+text+"endmodule\n"

def fragment():
    calls=[n for n in ast.walk(ast.parse(PATCH)) if isinstance(n,ast.Call)
        and isinstance(n.func,ast.Name) and n.func.id=='edit']
    body,=[n.args[1].value for n in calls if n.args[0].value=='wire TAGE_taken;']
    # Remove the optional display. Retain the original wires, masks and Trip instance.
    return body[:body.rindex('`ifdef VERILATOR')].replace('wire tc_raw;', 'wire tc_raw=raw;')

if __name__=='__main__':
    check()
    Path('Lookup.sv').write_text(cone())
    Path('Probe.sv').write_text((HERE/'probe.sv.in').read_text().replace('/* gates */',fragment()))
