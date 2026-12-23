"""Logical array budget, reproducing CBP header predictor sizing convention.
The nominal power-of-two table sizes exclude ports, replicas, speculative
checkpoints, transport, transient folded vectors and implementation wiring.
"""
from pathlib import Path
import os,hashlib,re
def size():
 src=Path(os.getenv('CBP_SRC','/tmp/rsd-e18/cbp'))/'cbp2016_tage_sc_l_192kb.h'
 assert hashlib.sha256(src.read_bytes()).hexdigest()=='2b707f06356878d8946e67a8e5775265e19cd8e131a32c1a604ca19860e3ef87'
 code=src.read_text()
 for k,v in {'LOGG':11,'NBANKHIGH':20,'NBANKLOW':10,'TBITS':10,'CWIDTH':3,'UWIDTH':1,'LOGB':18,'WIDTHNBITERLOOP':10,'LOOPTAG':10,'LOGL':8,'MAXHIST':3000}.items():
   assert re.search(r'#define\s+'+k+r'\s+'+str(v)+r'\b',code)
 bank=2048*(14+3+1)
 tage=20*bank+10*2048*(10+3+1)+16*5+(1<<18)+(1<<16)+3000+27+10
 loop=256*(2*10+10+4+4+1)
 sc=12+8*64+3*6*8+6*3*2048
 sc+=2*4096*6+40+2*2048*6
 sc+=2*2048*6+512*11+6*8
 sc+=2*1024*6+32*16+6*8
 sc+=2048*6+32*9+6*8
 sc+=512*6+8+2*1024*6+2*6*8+256*10+2*7
 official=tage+loop*2+sc
 # Charge 7 saturating WITHLOOP bits explicitly plus nominal 64-bit PRNG state.
 subtotal=tage+loop+sc+7+64
 print('tagged+bimodal+history',tage,'loop',loop,'SC',sc,'predictorsize',official,'corrected logical',subtotal)
 for banks in (0,1,2):
   row=2*4*(7+12*5)+10+2*3
   rows=64*banks
   add=rows*row+rows//2
   release=banks*bank
   net=subtotal+add-release
   assert add<=release
   print(f'{rows=} add={add} release={release} remaining={release-add} total={net} ({net/8192:.3f}KiB) pct={100*add/subtotal:.3f}%')
if __name__=='__main__':size()
