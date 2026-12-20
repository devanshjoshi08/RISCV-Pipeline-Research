    // SERVICE 0: original E10 implementation. 1: single service using RSD's physical
    // PHT arbitration. 2: up to two updates in lane order. Reads precede all writes.
    task automatic serve(input BranchResult br);
        PHT_IndexPath addr;
        serviced++;
        if (useTagged!=0) trainTagged(br);
        else if (serviceMode==2) begin
            addr=ToPHT_Index_Global(br.brAddr,br.globalHistory & indexMask);
            immediate[addr]=applyOutcome(immediate[addr],br.execTaken);
        end
    endtask

    always @(posedge port.clk) begin
        if (port.rst) begin
            baseTable[resetIndex[8:0]]=2'b10;
            immediate[resetIndex]=2'b10;
            for (int i=0;i<3;i++) banks[i][resetIndex[6:0]]='0;
            taggedTrain=0; taggedHit=0; taggedAlloc=0;
            changedProviders=0; evictedProviders=0;
            accepted=0; serviced=0; waiting=0; highWater=0; overflows=0; queuedCount=0;
            for (int i=0;i<FETCH_WIDTH;i++) begin
                taggedDir[i]<=0;
                registeredProvider[i]<=0;
                immediateRead[i]<=0;
            end
        end else begin
            for (int i=0;i<FETCH_WIDTH;i++) begin
                if (useTagged!=0) begin
                    taggedDir[i]<=dirFor(pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);
                    registeredProvider[i]<=longest(pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory)+1;
                end else if (serviceMode==2) immediateRead[i]<=immediate[phtRA[i]];
            end
            for (int i=0;i<INT_ISSUE_WIDTH;i++)
                if (port.brResult[i].valid && (jumpMode!=2 || port.brResult[i].isCondBr))
                    accepted++;
            if (serviceMode==2 || (serviceMode==0 && useTagged!=0)) begin
                for (int i=0;i<INT_ISSUE_WIDTH;i++)
                    if (port.brResult[i].valid && (jumpMode!=2 || port.brResult[i].isCondBr))
                        serve(port.brResult[i]);
            end else begin
                if (pushPhtQueue) begin
                    if (full || waiting>=PHT_QUEUE_SIZE) overflows++;
                    deferred[tailPtr]=port.brResult[INT_ISSUE_WIDTH-1];
                    waiting++; queuedCount++;
                    if (waiting>highWater) highWater=waiting;
                end
                if (popPhtQueue) begin
                    serve(deferred[headPtr]);
                    waiting--;
                end else begin
                    for (int i=0;i<INT_ISSUE_WIDTH;i++)
                        if (phtWE[i]) serve(port.brResult[i]);
                end
            end
        end
    end
    final $display("SERVICE_STATS %0d %0d %0d %0d %0d %0d %0d %0d",accepted,serviced,waiting,highWater,overflows,queuedCount,changedProviders,evictedProviders);
