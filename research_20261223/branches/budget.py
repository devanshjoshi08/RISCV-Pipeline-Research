"""Nominal storage estimate. Excludes common speculative predictor infrastructure."""
BASE=1559831
SLACK=192*8192-BASE
# FIFO repeats cycle only, tags zero mean invalid. 48-bit canonical PC.
TRACK=128*(48+4*64+8+6)+32*2
CACHE=512*(48+3*64)
ACTIVE=16*(48+2*64+8+5+1)+4
PENDING=64*(48+1+1+6)+13
TOTAL=TRACK+CACHE+ACTIVE+PENDING
HALF_BIMODAL=(1<<17)+(1<<15)
EXTRA_BANKS=(2*14+3*18)*2048
print('base %d bits, margin %d bits'%(BASE,SLACK))
print('tracked %d, anchor %d, active %d, pending %d bits, C1 %.3f KiB'%(TRACK,CACHE,ACTIVE,PENDING,TOTAL/8192))
for name,bits in [('base+C1',BASE+TOTAL),('small',BASE-HALF_BIMODAL),('small+C1',BASE-HALF_BIMODAL+TOTAL),('large',BASE+EXTRA_BANKS)]:
 print('%9s %d bits %.3f KiB'%(name,bits,bits/8192))
HALF_TILE=TOTAL-CACHE//2
PAG2_TRACK=128*(48+32+6+5)+32*2
PAG2_TABLE=2048*(16+2+1)+512*2
PAG2_PENDING=64*(32+1+2)
PAG2=PAG2_TRACK+PAG2_TABLE+PAG2_PENDING
print('C2 add-on %.3f KiB. Shared label queue, separate PAg state. Small+C2 %.3f KiB'%((PAG2+HALF_TILE)/8192,(BASE-HALF_BIMODAL+PAG2+HALF_TILE)/8192))
PAG8=8192*(15+2+1)+2048*2+PAG2_PENDING+PAG2_TRACK+PENDING
print('P8 add-on %.3f KiB. Small+P8 %.3f KiB'%(PAG8/8192,(BASE-HALF_BIMODAL+PAG8)/8192))
