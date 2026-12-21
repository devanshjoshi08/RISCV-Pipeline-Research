"""Add a read-only monitor. No assignments to core logic."""
from pathlib import Path

src = Path('Scheduler/MemoryDependencyPredictor.sv')
s = src.read_text()
assert s.count('endmodule : MemoryDependencyPredictor') == 1
core='TestMain.main.main.core.'
mt=core+'mtStage.'
ls=core+'loadStoreUnitIF.'
q=core+'loadQueue.'
cm=core+'cmStage.'
rn=core+'rnStage.'
rc=core+'recoveryManagerIF.'
lines=['always @(posedge port.clk) begin : triggerProbe', 'if (!port.rst) begin']
tick='TestMain.numCommittedRISCV_Op'
def display(kind, condition, **args):
    fields={'cycle':'mdCycle+1','count':tick,**args}
    fmt=' '.join(f'{k}=%0d' for k in fields)
    lines.append(f'if ({condition}) $display("TR_{kind} {fmt}",'+','.join(fields.values())+');')

pick=q+'pickedPtr[0]'
entry=q+'loadQueue['+pick+'].'
display('TRAIN','loadStoreUnit.memAccessOrderViolation[0]',
        idx='ToMDT_Index(loadStoreUnit.conflictLoadPC[0])',load='loadStoreUnit.conflictLoadPC[0]',
        store=mt+'stIqData[0].pc',sid=mt+'stIqData[0].opId.sid',al=mt+'stIqData[0].activeListPtr',
        va=mt+'stPipeReg[0].addrOut',pa=mt+'stPipeReg[0].phyAddrOut',
        execute=ls+'executeStore[0]',valid=mt+'stPipeReg[0].valid',regok=mt+'stRegValid[0]',
        update=mt+'stUpdate[0]',flush=mt+'stFlush[0]',replace=mt+'replaceStoreByLoad',
        picked=q+'picked[0]',ptr=pick,pc=entry+'pc',block=entry+'address',
        finished=entry+'finished',srcok=entry+'regValid',match=q+'addrMatch[0]['+pick+']',
        first=q+'executedLoadQueuePtrByStore[0]',head=q+'headPtr',tail=q+'tailPtr')
lines.append(f'if ({tick}>=536350 && {tick}<=536750) begin')
for kind,i0 in [('LOAD','ld'),('STORE','st')]:
    pipe=mt+i0+'PipeReg[0].'
    iq=mt+i0+'IqData[0].'
    display(kind,ls+'execute'+kind.title()+'[0]',
            pc=iq+'pc',sid=iq+'opId.sid',al=iq+'activeListPtr',lq=iq+'loadQueuePtr',sq=iq+'storeQueuePtr',
            va=pipe+'addrOut',pa=pipe+'phyAddrOut',size=iq+'memOpInfo.memAccessMode.size',
            valid=pipe+'valid',regok=pipe+'regValid',update=mt+i0+'Update[0]',flush=mt+i0+'Flush[0]',
            head=q+'headPtr',tail=q+'tailPtr')
display('REC',rc+'toRecoveryPhase',head=rc+'flushRangeHeadPtr',tail=rc+'flushRangeTailPtr',
        all=rc+'flushAllInsns',commit=cm+'toRecoveryPhase',cause=cm+'recoveryCause')
for i in [0,1]:
    lane=f'[{i}]'
    r=rn+'alEntry'+lane+'.'
    t=rn+'nextStage'+lane+'.'
    c=cm+'alReadData'+lane+'.'
    display('RENAME',rn+'update'+lane,pc=r+'pc',sid=r+'opId.sid',al=t+'activeListPtr',
            lq=t+'loadQueuePtr',sq=t+'storeQueuePtr',load=r+'isLoad',store=r+'isStore',
            idx='mdtRA'+lane,pred='prediction'+lane)
    display('COMMIT',cm+'commit'+lane,pc=c+'pc',sid=c+'opId.sid',load=c+'isLoad',store=c+'isStore',
            branch=c+'isBranch',state=cm+'execState'+lane,redirect=cm+'toRecoveryPhase')
    b=core+'intRwStage.brResult'+lane+'.'
    display('BRANCH',b+'valid',pc=b+'brAddr',sid=core+'intRwStage.pipeReg'+lane+'.opId.sid',
            mispred=b+'mispred',pred=b+'predTaken',actual=b+'execTaken')
lines += ['end','end','end','']
src.write_text(s.replace('endmodule : MemoryDependencyPredictor','\n'.join(lines)+'endmodule : MemoryDependencyPredictor'))
