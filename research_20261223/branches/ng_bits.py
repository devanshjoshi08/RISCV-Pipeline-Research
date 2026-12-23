"""Logical bits, excluding all speculative checkpoints and port/mux overhead.
Header-reported cost followed by a conservative inventory of additional state.
"""
import csv
def ref(h):
 tage=28*1024*2*19+32768+2*(32768>>h)+5000+27+12+3*7*(7*64+1)+8+36
 sc=11*2*32+15+6*(2*2048+2)+704*6
 gh=(5+4+1+1)*2048*6+1024*6+53+11+10+12
 imli=4*2048*6+4*11+2*(10+14)+2*6*32
 local=(4+4+3+3)*2048*6+128*25+32*30+16*45+32*17+2*6*32
 return sum([tage,sc,gh,imli,local])
def extra():
 # COUNT50 etc[64][8] and global [8]. BiasLMAP[4]. PrevRegion, PCBLOCK.
 # Charge all transient local context hashes and state beyond the header
 # where explicitly indicated. The 32-bit pointer participates in RNG.
 return 3*7*(8*65-(7*64+1))+2*6+56+10+32+28*(23+13+14)
def sketch(width,key=True,labels=2,depth=1,rows=128):
 counters=2*depth
 return (width*(27-int(key))*labels*depth+12+counters)*rows+rows//2
def main():
 assert ref(1)==1567981
 variants=[('stock',1,0),('key3',3,sketch(3)),('pc3',3,sketch(3,False)),('key2',2,sketch(2)),('key1',2,sketch(1)),('flip3',2,sketch(3,True,1)),('stream',1,32*7+160)]
 with open('ng_bits.csv','w') as f:
  w=csv.writer(f);w.writerow(['mode','hystshift','reported_before','orig_extra','policy_cost','estimate','delta','spare_192KiB'])
  for name,h,t in variants:
   v=ref(h)+extra()+t
   w.writerow([name,h,ref(h),extra(),t,v,v-ref(1)-extra(),192*8192-v])
   assert v<=ref(1)+extra() or h==1
if __name__=='__main__':main()
