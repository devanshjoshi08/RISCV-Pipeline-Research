#!/usr/bin/env python3
"""Create position-independent, hand-encoded RV64I whole-core images."""
from pathlib import Path
import sys
BOOT, SIG = 0x8000_0000, 0x8000_1000
def i(op,rd,f3,rs1,imm): return ((imm&0xfff)<<20)|(rs1<<15)|(f3<<12)|(rd<<7)|op
def store(f3,rs1,rs2,imm): return (((imm>>5)&0x7f)<<25)|(rs2<<20)|(rs1<<15)|(f3<<12)|((imm&31)<<7)|0x23
def br(f3,a,b,off): return (((off>>12)&1)<<31)|(((off>>5)&0x3f)<<25)|(b<<20)|(a<<15)|(f3<<12)|(((off>>1)&15)<<8)|(((off>>11)&1)<<7)|0x63
def addi(d,s,x): return i(0x13,d,0,s,x)
def ld(d,s,x): return i(0x03,d,3,s,x)
def sd(d,s,x): return store(3,s,d,x)
def auipc(d,x): return (x<<12)|(d<<7)|0x17
def csrrw(d,csr,s): return (csr<<20)|(s<<15)|(1<<12)|(d<<7)|0x73
def beq(a,b,x): return br(0,a,b,x)
def bne(a,b,x): return br(1,a,b,x)
def jal(d,x): return (((x>>20)&1)<<31)|(((x>>1)&0x3ff)<<21)|(((x>>11)&1)<<20)|(((x>>12)&0xff)<<12)|(d<<7)|0x6f
def raw(x): return ('raw',x)
def assemble(items):
 labels={}; pc=BOOT
 for x in items:
  if isinstance(x,str): labels[x]=pc
  elif x[0]=='org':
   if x[1] < pc or (x[1]-pc)%4: raise ValueError(f'bad org {x[1]:x} at {pc:x}')
   pc=x[1]
  else: pc += 8 if x[0] in ('sig_addr','addr') else 4
 out=[]; pc=BOOT
 for x in items:
  if isinstance(x,str): continue
  if x[0]=='org':
   while pc < x[1]: out.append(addi(0,0,0)); pc += 4
   continue
  if x[0] in ('sig_addr','addr'):
   target=SIG if x[0]=='sig_addr' else x[2]
   delta=target-pc; hi=(delta+0x800)>>12; lo=delta-(hi<<12)
   out += [auipc(x[1],hi),addi(x[1],x[1],lo)]; pc += 8; continue
  if x[0] in ('beq','bne'): w=(beq if x[0]=='beq' else bne)(x[1],x[2],labels[x[3]]-pc)
  elif x[0]=='jal': w=jal(x[1],labels[x[2]]-pc)
  else: w=x[1]
  out.append(w); pc+=4
 return out
# x3 stays path-dependent through the architectural store.
def finish(): return [('sig_addr',2),raw(sd(3,2,0)),raw(jal(0,0))]
TESTS={
'taken':[raw(addi(1,0,1)),('beq',1,1,'yes'),raw(addi(3,0,99)),'yes',raw(addi(3,0,11))]+finish(),
'not_taken':[raw(addi(1,0,0)),('bne',1,0,'bad'),raw(addi(3,0,12)),('jal',0,'done'),'bad',raw(addi(3,0,99)),'done']+finish(),
'correct':[raw(addi(1,0,0)),('bne',1,0,'bad'),raw(addi(3,0,13)),('jal',0,'done'),'bad',raw(addi(3,0,99)),'done']+finish(),
'mispredict':[raw(addi(1,0,1)),('beq',1,1,'yes'),raw(addi(3,0,99)),'yes',raw(addi(3,0,14))]+finish(),
'back_to_back':[raw(addi(1,0,1)),('bne',1,1,'bad'),('beq',1,1,'two'),
 'bad',raw(addi(3,0,99)),'two',raw(addi(3,0,15))]+finish(),
'stalled':[raw(addi(1,0,1)),('beq',1,1,'yes'),raw(addi(3,0,99)),'yes',raw(addi(3,0,16))]+finish(),
'branch_followed_exception':[('addr',2,BOOT+0x100),raw(csrrw(0,0x305,2)),
 raw(addi(1,0,1)),('beq',1,1,'fault'),raw(addi(3,0,99)),'fault',raw(0),
 ('org',BOOT+0x100),raw(addi(3,0,18))]+finish(),
'late_fault':[('addr',5,BOOT+0x100),raw(csrrw(0,0x305,5)),
 # An older misaligned load is a real architectural exception in the selected
 # configuration.  Its younger independent branch may resolve before commit
 # redirects and kills it.
 ('addr',2,0x80002001),raw(ld(4,2,0)),raw(addi(1,0,1)),
 ('beq',1,1,'yes'),raw(addi(3,0,99)),'yes',raw(addi(3,0,17)),
 'wait',('jal',0,'wait'),('org',BOOT+0x100),raw(addi(3,0,19))]+finish(),}
EXPECT={'taken':11,'not_taken':12,'correct':13,'mispredict':14,'back_to_back':15,
        'stalled':16,'branch_followed_exception':18,'late_fault':19}
def main(out):
 out.mkdir(parents=True,exist_ok=True)
 for name,prog in TESTS.items():
  data=bytearray(0x1100)
  for n,w in enumerate(assemble(prog)): data[4*n:4*n+4]=w.to_bytes(4,'little')
  (out/f'core_{name}.hex').write_text(''.join(f'{v:02x}\n' for v in data))
 (out/'core_expected.txt').write_text('\n'.join(f'{x} {EXPECT[x]}' for x in TESTS)+'\n')
if __name__=='__main__': main(Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent/'images'))
