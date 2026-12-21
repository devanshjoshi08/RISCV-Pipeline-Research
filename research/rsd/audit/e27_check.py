"""Differential unit checks on E27's generated SystemVerilog with Icarus."""
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

src=Path(sys.argv[1])
g=(src/'FetchUnit/Gshare.sv').read_text()
op=(src/'Decoder/OpFormat.sv').read_text()
exe=(src/'Pipeline/IntegerBackEnd/IntegerExecutionStage.sv').read_text()
def body(text,first,last):
    return text[text.index(first):text.index(last,text.index(first))+len(last)]

# Isolate the exact expressions from the built source. The guard uses
# flattened vector inputs, supplied as fully determined truth-table rows.
backward=re.search(r'brResult\[i\].backward = (.*);',exe)[1].replace('brSubInfo[i].brDisp','disp')
guard=body(g,'updateHistory[i] = next.btbHit',';').replace('next.','')
supp=re.search(r'if \(([^\n]+)\)\n +suppressed\+\+;',g)[1].replace('next.','')
sv="""module check;
typedef logic [29:0] BranchGlobalHistoryPath;
typedef logic [31:0] AddrPath;
typedef logic [19:0] BranchDisplacement;
typedef logic [6:0] RISCV_OpCode;
localparam ADDR_WIDTH=32, BR_DISP_WIDTH=20;
int historyMode;
"""
sv+=body(g,'function automatic logic [9:0] next10','    endfunction\n    int historyBits').split('    int historyBits')[0]
btype=op.rindex('typedef struct packed',0,op.index('} RISCV_ISF_B;'))
sv+='\n'+body(op[btype:],'typedef struct packed','} RISCV_ISF_B;')+'\n'
sv+=body(op,'function automatic BranchDisplacement GetBranchDisplacement','endfunction')+'\n'
sv+=body(op,'function automatic AddrPath ExtendBranchDisplacement','endfunction')+'\n'
sv+="""
int fp, y, b, j, i;
logic [29:0] h, expected;
logic [31:0] word;
BranchDisplacement disp;
logic [1:0] btbHit, readIsCondBr, updateBrHistory, brPredTaken, updateHistory;
logic excluded;
initial begin
  fp=$fopen("tests","r");
  j=0;
  while ($fscanf(fp,"%d %h %d %d %h",historyMode,h,y,b,expected)==5) begin
    if (advance(h,y[0],b[0])!==expected)
      $fatal(1,"history %0d %h %0d %0d expected %h",historyMode,h,y,b,expected);
    j++;
  end
  $display("%0d differential transitions",j);
  for (j=-4096;j<=4094;j+=2) begin
    word={j[12],j[10:5],13'b0,j[4:1],j[11],7'h63};
    disp=GetBranchDisplacement(word);
    if (ExtendBranchDisplacement(disp)!==j || (BACKWARD)!==(j<0)) $fatal(1,"offset %0d",j);
  end
  $display("4096 B-type displacements");
  for (j=0;j<256;j++) begin
    {btbHit,readIsCondBr,updateBrHistory,brPredTaken}=j[7:0];
    for (i=0;i<2;i++) begin
      GUARD
    end
    excluded=updateBrHistory[0] && brPredTaken[0] && !readIsCondBr[0];
    if (updateHistory[0] !== (btbHit[0] && readIsCondBr[0] && updateBrHistory[0])) $fatal(1);
    if (updateHistory[1] !== (btbHit[1] && readIsCondBr[1] && updateBrHistory[1] && !excluded)) $fatal(1);
    if ((SUPP) !== (btbHit[1] && readIsCondBr[1] && updateBrHistory[1] && excluded)) $fatal(1);
  end
  $display("256 lane guard and suppression combinations");
end
endmodule
""".replace('BACKWARD',backward).replace('GUARD',guard).replace('SUPP',supp)

# Reference model unpacks each field in arithmetic rather than SV slices.
def model(m,h,y,b):
    direction=h%2
    if m==30:
        return (2*h+y)%(2**30)
    if m in (35,36):
        run=h//2**22
        if m==35:
            run=run+1 if direction==y else 0
        elif b:
            run=run+1 if y else 0
        return min(run,255)*2**22+(2*h+y)%2**22
    assert m==37
    lengths=[(h//d)%radix+1 for d,radix in zip((2,512,65536,8388608),(256,128,128,128))]
    if direction==y:
        lengths[0]=min(lengths[0]+1,256)
    else:
        lengths=[1,min(128,lengths[0]),*lengths[1:3]]
    return y+sum((v-1)*d for v,d in zip(lengths,(2,512,65536,8388608)))

with tempfile.TemporaryDirectory(prefix='rsd-audit-e27-') as w:
    tmp=Path(w)
    (tmp/'test.sv').write_text(sv)
    rng=random.Random(27)
    with (tmp/'tests').open('w') as f:
        for m in (30,35,36,37):
            for count in range(256):
                for d in (0,1):
                    for y in (0,1):
                        for b in (0,1):
                            for pattern in (0,2**30-1,rng.randrange(2**30)):
                                if m==37:
                                    h=pattern//512*512+count*2+d
                                else:
                                    h=count*2**22+(pattern%2**22)//2*2+d
                                print(m,format(h,'x'),y,b,format(model(m,h,y,b),'x'),file=f)
    subprocess.run(['iverilog','-g2012','-o','check','test.sv'],cwd=w,check=True)
    subprocess.run(['vvp','check'],cwd=w,check=True)
