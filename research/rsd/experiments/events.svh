    // Passive windows only. Each center is a native 24-call write cycle.
    function automatic bit nearEvent(longint cycleIndex, longint center);
        return cycleIndex>=center-100 && cycleIndex<=center+140;
    endfunction
    always @(posedge clk) begin : observeEvents
        longint t;
        t=main.main.core.memoryDependencyPredictor.mdCycle+1;
        if (!rstOut && (nearEvent(t,12256) || nearEvent(t,383717) ||
            nearEvent(t,1353597) || nearEvent(t,178995) ||
            nearEvent(t,524085) || nearEvent(t,2191209))) begin
            if (main.main.core.loadStoreUnitIF.executeLoad[0])
                $display("EV %0d L %x %0d %0d %x %0d %0d",t,
                    main.main.core.loadStoreUnitIF.executedLoadPC[0],
                    main.main.core.mtStage.ldIqData[0].opId.sid,
                    main.main.core.mtStage.ldIqData[0].activeListPtr,
                    main.main.core.loadStoreUnitIF.executedLoadAddr[0],
                    main.main.core.loadStoreUnitIF.executedLoadQueuePtrByLoad[0],
                    main.main.core.loadStoreUnitIF.executedLoadRegValid[0]);
            if (main.main.core.loadStoreUnitIF.executeStore[0])
                $display("EV %0d S %x %0d %0d %x %0d %x %0d %0d",t,
                    main.main.core.mtStage.stIqData[0].pc,
                    main.main.core.mtStage.stIqData[0].opId.sid,
                    main.main.core.mtStage.stIqData[0].activeListPtr,
                    main.main.core.loadStoreUnitIF.executedStoreAddr[0],
                    main.main.core.loadStoreUnitIF.memAccessOrderViolation[0],
                    main.main.core.loadStoreUnitIF.conflictLoadPC[0],
                    main.main.core.loadQueue.picked[0],main.main.core.loadQueue.pickedPtr[0]);
            for (int j=0;j<2;j++) begin
                if (main.main.core.intRwStage.brResult[j].valid)
                    $display("EV %0d B %x %0d %0d %0d %0d %0d %x",t,
                        main.main.core.intRwStage.brResult[j].brAddr,
                        main.main.core.intRwStage.pipeReg[j].opId.sid,
                        main.main.core.intRwStage.iqData[j].activeListPtr,
                        main.main.core.intRwStage.brResult[j].predTaken,
                        main.main.core.intRwStage.brResult[j].execTaken,
                        main.main.core.intRwStage.brResult[j].mispred,
                        main.main.core.intRwStage.brResult[j].nextAddr);
                if (main.main.core.cmStage.commit[j])
                    $display("EV %0d C %x %0d", t,
                        main.main.core.cmStage.alReadData[j].pc,main.main.core.cmStage.alReadData[j].opId.sid);
            end
            if (main.main.core.recoveryManagerIF.toRecoveryPhase)
                $display("EV %0d R %s %0d %0d %0d",t,
                    main.main.core.recoveryManager.regState.refetchType.name(),
                    main.main.core.recoveryManagerIF.flushRangeHeadPtr,
                    main.main.core.recoveryManagerIF.flushRangeTailPtr,
                    main.main.core.recoveryManagerIF.flushAllInsns);
        end
    end
