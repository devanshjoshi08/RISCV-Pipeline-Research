"""Instrument pinned RSD after E8 hooks. Simulation diagnostics only."""
from pathlib import Path

def change(name, *pairs):
    p = Path('Scheduler') / (name + '.sv')
    s = p.read_text()
    for old,new in pairs:
        assert s.count(old)==1, old
        s = s.replace(old, new)
    p.write_text(s)

change('MemoryDependencyPredictor',
('    // Pipeline training', '''    // E13. Track a conflict by the dynamic store's active-list slot.
    // Clear stale data at every dispatch, including reuse after a squash.
    int policy, nWrites, nReq, nSkipped, nCommit;
    logic [63:0] deferred;
    MDT_IndexPath delayedIndex[64], commitIndex;
    PC_Path storePcReg, loadPcReg, producerPc[64];
    int producerSerial[64];
    logic commitHit;
    initial begin
        if (!$value$plusargs("POLICY=%d",policy)) policy=0;
        assert(policy>=0 && policy<=4 && COMMIT_WIDTH==2);
        $display("POLICY %0d",policy);
    end
    always_comb begin
        commitHit=FALSE;
        commitIndex='0;
        for (int i=0; i<COMMIT_WIDTH; i++) begin
            if (TestMain.main.main.core.cmStage.commit[i] &&
                deferred[TestMain.main.main.core.activeList.headPtrList[i]]) begin
                commitHit=TRUE;
                commitIndex=delayedIndex[TestMain.main.main.core.activeList.headPtrList[i]];
            end
        end
    end
    always_ff @(posedge port.clk) begin : followStore
        int hits;
        hits=0;
        storePcReg<=TestMain.main.main.core.mtStage.stIqData[0].pc;
        loadPcReg<=loadStoreUnit.conflictLoadPC[0];
        if (port.rst) begin
            deferred<='0;
            nWrites<=0;
            nReq<=0;
            nSkipped<=0;
            nCommit<=0;
        end else begin
            for (int i=0;i<COMMIT_WIDTH;i++) begin
                if (TestMain.main.main.core.cmStage.commit[i] &&
                    deferred[TestMain.main.main.core.activeList.headPtrList[i]]) begin
                    hits++;
                    assert(TestMain.main.main.core.cmStage.isStore[i]);
                    assert(producerPc[TestMain.main.main.core.activeList.headPtrList[i]] ==
                           TestMain.main.main.core.cmStage.alReadData[i].pc);
                    assert(producerSerial[TestMain.main.main.core.activeList.headPtrList[i]] ==
                           TestMain.main.main.core.cmStage.alReadData[i].opId.sid);
                    deferred[TestMain.main.main.core.activeList.headPtrList[i]]<=0;
                end
            end
            if (policy==1) assert(hits<=1);
            nCommit<=nCommit+hits;
            for (int i=0;i<DISPATCH_WIDTH;i++)
                if (TestMain.main.main.core.dsStage.update[i])
                    deferred[TestMain.main.main.core.dsStage.pipeReg[i].activeListPtr]<=0;
            if (loadStoreUnit.memAccessOrderViolation[0]) begin
                deferred[loadStoreUnit.trainingStorePtr[0]]<=1;
                delayedIndex[loadStoreUnit.trainingStorePtr[0]]<=ToMDT_Index(loadStoreUnit.conflictLoadPC[0]);
                producerPc[loadStoreUnit.trainingStorePtr[0]]<=TestMain.main.main.core.mtStage.stIqData[0].pc;
                producerSerial[loadStoreUnit.trainingStorePtr[0]]<=TestMain.main.main.core.mtStage.stIqData[0].opId.sid;
            end
            if (learnValid[0]) begin
                nReq<=nReq+1;
                if (skipWrite[0]) nSkipped<=nSkipped+1;
                assert(ToMDT_Index(loadPcReg)==learnIndex[0]);
            end
            if (mdtWE[0] && !erase) nWrites<=nWrites+1;
        end
    end
    final $display("TRAIN %0d %0d %0d %0d",nReq,nWrites,nSkipped,nCommit);

    // Pipeline training'''),
('        // Preserve real writes', '''        if (policy==1) begin
            mdtWE[0]=commitHit;
            mdtWA[0]=commitIndex;
        end
        // Preserve real writes'''))

change('WakeupLogic',
('    // Source status of dispatched instructions.', '''    // A table of static (load, store) pairs. At dispatch only older
    // unissued stores can supply a dependency. No changes to replay.
    int policy;
    int loads, protectedLoads, matchedLoads, edges, allEdges;
    int newLoads, newProtected, newMatched, newEdges, newAll;
    logic [63:0] taggedValid;
    PC_Path taggedLoad[64], taggedStore[64];
    PC_Path storePC[ISSUE_QUEUE_ENTRY_NUM], nextStorePC[ISSUE_QUEUE_ENTRY_NUM];
    PC_Path dpc[DISPATCH_WIDTH];
    logic [5:0] ix[DISPATCH_WIDTH];
    logic [ISSUE_QUEUE_ENTRY_NUM-1:0] rawMask[DISPATCH_WIDTH];
    initial if (!$value$plusargs("POLICY=%d",policy)) policy=0;
    wire [5:0] trainSlot=TestMain.main.main.core.memoryDependencyPredictor.loadPcReg[7:2];
    always_ff @(posedge port.clk) begin
        if (port.rst) begin
            taggedValid<='0;
            loads<=0; protectedLoads<=0; matchedLoads<=0; edges<=0; allEdges<=0;
            for(int j=0;j<ISSUE_QUEUE_ENTRY_NUM;j++) storePC[j]<='0;
        end else begin
            if (TestMain.main.main.core.memoryDependencyPredictor.learnValid[0] &&
                !TestMain.main.main.core.memoryDependencyPredictor.skipWrite[0]) begin
                taggedValid[trainSlot]<=1;
                taggedLoad[trainSlot]<=TestMain.main.main.core.memoryDependencyPredictor.loadPcReg;
                taggedStore[trainSlot]<=TestMain.main.main.core.memoryDependencyPredictor.storePcReg;
            end
            for(int j=0;j<ISSUE_QUEUE_ENTRY_NUM;j++) storePC[j]<=nextStorePC[j];
            loads<=loads+newLoads;
            protectedLoads<=protectedLoads+newProtected;
            matchedLoads<=matchedLoads+newMatched;
            edges<=edges+newEdges; allEdges<=allEdges+newAll;
        end
    end
    final $display("MASKS %0d %0d %0d %0d %0d",loads,protectedLoads,matchedLoads,edges,allEdges);
    // Source status of dispatched instructions.'''),
('        // Memory dependent prediction', '''        nextStorePC=storePC;
        newLoads=0; newProtected=0; newMatched=0; newEdges=0; newAll=0;
        // Memory dependent prediction'''),
('            if (dispatchStore[i]) begin', '''            dpc[i]=TestMain.main.main.core.dsStage.pipeReg[i].pc;
            ix[i]=dpc[i][7:2];
            rawMask[i]='0;
            if (policy==2) memDependencyPred[i]=TRUE;
            if (policy>=3)
                memDependencyPred[i]=taggedValid[ix[i]] && taggedLoad[ix[i]]==dpc[i];
            if (dispatchLoad[i]) newLoads++;
            if (dispatchStore[i]) begin
                nextStorePC[port.writePtr[i]]=dpc[i];'''),
('                dependStoreBitVector[i] = storeBitVector;', '''                rawMask[i]=storeBitVector;
                dependStoreBitVector[i] = storeBitVector;
                if (policy==4)
                    for (int j=0;j<ISSUE_QUEUE_ENTRY_NUM;j++)
                        if (nextStorePC[j]!=taggedStore[ix[i]]) dependStoreBitVector[i][j]=0;
                newProtected++;
                if (|dependStoreBitVector[i]) newMatched++;
                newEdges+=$countones(dependStoreBitVector[i]);
                newAll+=$countones(rawMask[i]);'''))
