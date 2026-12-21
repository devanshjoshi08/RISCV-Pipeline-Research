"""Train the BTB on resolved direct conditionals even on fall-through. Keep redirects unchanged."""
from pathlib import Path
def edit(f,a,b,n=1):
    p=Path(f);s=p.read_text()
    assert s.count(a)==n,a
    p.write_text(s.replace(a,b))
edit('FetchUnit/FetchUnitTypes.sv','typedef struct packed // struct BranchResult\n{','typedef struct packed // struct BranchResult\n{\n    PC_Path directTarget;')
edit('Pipeline/IntegerBackEnd/IntegerExecutionStage.sv','            brResult[i].brAddr = ToPC_FromAddr(pc[i]);','''            brResult[i].brAddr = ToPC_FromAddr(pc[i]);
            brResult[i].directTarget = ToPC_FromAddr(pc[i]+ExtendBranchDisplacement(brSubInfo[i].brDisp));''')
f='FetchUnit/BTB.sv'
edit(f,'port.brResult[i].valid && port.brResult[i].execTaken;', 'port.brResult[i].valid && (port.brResult[i].execTaken || port.brResult[i].isCondBr);',2)
edit(f,'ToBTB_Addr(port.brResult[i].nextAddr);','ToBTB_Addr(port.brResult[i].execTaken ? port.brResult[i].nextAddr : port.brResult[i].directTarget);')
edit(f,'    logic updateBtb;','''    logic updateBtb;
    int bRequests, bTaken, bWrites, bOverflow;
    always_ff @(posedge port.clk) begin
        if (port.rst) begin
            bRequests<=0;bTaken<=0;bWrites<=0;bOverflow<=0;
        end else begin
            bRequests<=bRequests+int\'(updateBtb)+int\'(pushBtbQueue);
            bTaken<=bTaken+int\'(port.brResult[0].valid && port.brResult[0].execTaken)
                +int\'(port.brResult[1].valid && port.brResult[1].execTaken);
            bWrites<=bWrites+int\'(btbWE[0])+int\'(btbWE[1]);
            bOverflow<=bOverflow+int\'(full && pushBtbQueue);
            for (int k=0;k<INT_ISSUE_WIDTH;k++) if (port.brResult[k].valid
                && port.brResult[k].isCondBr && port.brResult[k].execTaken)
                assert(port.brResult[k].nextAddr==port.brResult[k].directTarget);
        end
    end
    final $display("BTB_TC %0d %0d %0d %0d", bRequests,bTaken,bWrites,bOverflow);''')
