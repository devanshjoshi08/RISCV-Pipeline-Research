"""Add simulation-only matched service paths on top of E10. Run in a scratch RSD tree."""
from pathlib import Path
here = Path(__file__).resolve().parent


def change(name, old, new, count=1):
    f = Path(name)
    s = f.read_text()
    if s.count(old) != count:
        raise ValueError((name, old))
    f.write_text(s.replace(old, new))


change('FetchUnit/FetchUnitTypes.sv', '    PHT_EntryPath phtPrevValue;',
       '    logic [1:0] savedProvider;\n    PHT_EntryPath phtPrevValue;', 2)
f = 'Pipeline/FetchStage/FetchStageIF.sv'
change(f, '    PHT_EntryPath phtPrevValue', '    logic [1:0] savedProvider[FETCH_WIDTH];\n    PHT_EntryPath phtPrevValue')
change(f, '        phtPrevValue', '        savedProvider,\n        phtPrevValue', 2)
change('Pipeline/FetchStage/FetchStage.sv', '            brPred[i].phtPrevValue =',
       '            brPred[i].savedProvider = port.savedProvider[i];\n            brPred[i].phtPrevValue =')
change('Pipeline/IntegerBackEnd/IntegerExecutionStage.sv', '            brResult[i].phtPrevValue =',
       '            brResult[i].savedProvider = bPred[i].savedProvider;\n            brResult[i].phtPrevValue =')
f = 'FetchUnit/Gshare.sv'
change(f, '    int jumpMode;', '''    int serviceMode, providerMode, changedProviders, evictedProviders;
    int accepted, serviced, waiting, highWater, overflows, queuedCount;
    BranchResult deferred[PHT_QUEUE_SIZE];
    PHT_EntryPath immediate[PHT_ENTRY_NUM];
    PHT_EntryPath immediateRead[FETCH_WIDTH];
    logic [1:0] registeredProvider[FETCH_WIDTH];
    initial begin
        if (!$value$plusargs("SERVICE=%d",serviceMode)) serviceMode=0;
        if (!$value$plusargs("PROVIDER=%d",providerMode)) providerMode=0;
        $display("E12 %0d %0d",serviceMode,providerMode);
    end
    int jumpMode;''')
change(f, '        oldDir=dirFor(addr,hist);', '''        if (b+1!=int'(result.savedProvider)) changedProviders++;
        if (providerMode!=0) begin
            b=int'(result.savedProvider)-1;
            if (b>=0 && (!banks[b][ti(b,addr,hist)].v ||
                         banks[b][ti(b,addr,hist)].tagbits!=tt(b,addr,hist))) begin
                evictedProviders++;
                return;
            end
        end
        oldDir=(b<0) ? baseTable[addr[10:2]][1] : banks[b][ti(b,addr,hist)].ctr[1];''')
s = Path(f).read_text()
change(f, s[s.index('    // Snapshot all predictions'):s.index('    final $display("TAGSTATS')],
       (here/'service.svh').read_text())
change(f, 'taggedDir[i] : phtRV[i][PHT_ENTRY_WIDTH - 1]',
       'taggedDir[i] : (serviceMode==2 ? immediateRead[i][1] : phtRV[i][PHT_ENTRY_WIDTH - 1])')
change(f, '        next.phtPrevValue = phtRV;', '''        next.savedProvider = registeredProvider;
        next.phtPrevValue = serviceMode==2 ? immediateRead : phtRV;''')
change('Verification/TestMain.sv', 'endmodule', (here/'retired.svh').read_text()+'\nendmodule')
