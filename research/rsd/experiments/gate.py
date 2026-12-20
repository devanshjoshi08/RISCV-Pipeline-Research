"""Add a store-age predicate on memory-predictor writes only.
Can be run on pristine RSD without the other experimental patches.
"""
from pathlib import Path
import sys
def edit(path,*pairs):
    p=Path(path)
    txt=p.read_text()
    for a,b in pairs:
        if txt.count(a)!=1: raise ValueError(a)
        txt=txt.replace(a,b)
    p.write_text(txt)
edit('LoadStoreUnit/LoadStoreUnitIF.sv',
     ('    logic memAccessOrderViolation [ STORE_ISSUE_WIDTH ];','    ActiveListIndexPath trainingStorePtr[STORE_ISSUE_WIDTH];\n    logic memAccessOrderViolation [ STORE_ISSUE_WIDTH ];'),
     ('        memAccessOrderViolation\n','        trainingStorePtr,\n        memAccessOrderViolation\n'),
     ('        memAccessOrderViolation,\n','        trainingStorePtr,\n        memAccessOrderViolation,\n'))
edit('Pipeline/MemoryBackEnd/MemoryTagAccessStage.sv',
     ('            memAccessOrderViolation[i] = FALSE;', '''            loadStoreUnit.trainingStorePtr[i] = stIqData[i].activeListPtr;
            memAccessOrderViolation[i] = FALSE;'''))
edit('Core.sv',('MemoryDependencyPredictor memoryDependencyPredictor( rnStageIF, loadStoreUnitIF );','''MemoryDependencyPredictor memoryDependencyPredictor(
            rnStageIF, loadStoreUnitIF, perfCounterIF.branchPredMiss,
            recoveryManagerIF.flushRangeHeadPtr, recoveryManagerIF.flushRangeTailPtr,
            recoveryManagerIF.flushAllInsns );'''))
p='Scheduler/MemoryDependencyPredictor.sv'
sim='--simulation' in sys.argv
select='''    int gateMode;
    initial begin
        if (!$value$plusargs("GATE=%d",gateMode)) gateMode=0;
        assert(gateMode>=0 && gateMode<=2);
        $display("GATE %0d",gateMode);
    end
''' if sim else '    localparam int gateMode=1;\n'
edit(p,('    LoadStoreUnitIF.MemoryDependencyPredictor loadStoreUnit\n','''    LoadStoreUnitIF.MemoryDependencyPredictor loadStoreUnit,
    input logic branchRedirect,
    input ActiveListIndexPath flushHead, flushTail,
    input logic flushAll
'''),
('    logic learnValid[STORE_ISSUE_WIDTH];',select+'''    logic learnValid[STORE_ISSUE_WIDTH];
    ActiveListIndexPath pendingStore[STORE_ISSUE_WIDTH];
    logic skipWrite[STORE_ISSUE_WIDTH];
    for (genvar k=0; k<STORE_ISSUE_WIDTH; k++) begin
        assign skipWrite[k] = (gateMode==2) ? branchRedirect :
            ((gateMode==1) && SelectiveFlushDetector(
                branchRedirect,flushHead,flushTail,flushAll,pendingStore[k]));
    end'''),
('            learnValid[i] <=','''            pendingStore[i] <= loadStoreUnit.trainingStorePtr[i];
            learnValid[i] <='''),
('mdtWE[i] = learnValid[i]', 'mdtWE[i] = learnValid[i] && !skipWrite[i]'))
if sim:
    edit(p,('            if (inject) forced<=1;', '''            if (learnValid[0] && branchRedirect)
                $display("INTERSECT %0d %0d %0d %0d %0d %0d %0d",mdCycle+1,learnIndex[0],pendingStore[0],flushHead,flushTail,flushAll,skipWrite[0]);
            if (inject) forced<=1;'''))
if not sim:
    # Hardware configurations can disable the performance monitor completely.
    # Export the same recovery-state predicate independently of monitoring.
    edit('Recovery/RecoveryManagerIF.sv',
         ('    logic toRecoveryPhase;', '    logic toRecoveryPhase;\n    logic branchRedirect;'),
         ('        phase,\n        toRecoveryPhase,\n        recoveredPC_FromRwCommit,',
          '        phase,\n        branchRedirect,\n        toRecoveryPhase,\n        recoveredPC_FromRwCommit,'))
    edit('Recovery/RecoveryManager.sv',
         ('        port.toRecoveryPhase = regState.phase == PHASE_RECOVER_0;',
          '''        port.toRecoveryPhase = regState.phase == PHASE_RECOVER_0;
        port.branchRedirect = regState.phase == PHASE_RECOVER_0 &&
            regState.refetchType == REFETCH_TYPE_BRANCH_TARGET;'''))
    edit('Core.sv', ('perfCounterIF.branchPredMiss,','recoveryManagerIF.branchRedirect,'))
