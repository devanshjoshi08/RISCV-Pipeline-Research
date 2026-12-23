"""Sensitivity to mux ordering and fully flop-based readout."""
from pathlib import Path
import csv,math,functools
import residue_cost as c
from residue_cost import bits,models,chart
@functools.lru_cache(None)
def ordered(positions,step,limit):
    depth=bits(limit+1)
    st=sum(1<<p for p in positions)
    reachable=[st]*(1<<depth)
    cost=[0]*(1<<depth)
    for used in range(1,1<<depth):
       low=used&-used
       r=reachable[used^low];reachable[used]=r|(r<<(low*step))
       cost[used]=min(cost[used^b]+reachable[used^b].bit_count() for b in [1<<i for i in range(depth)] if used&b)
    return cost[-1],depth
def rows():
   for cfg in models():
     for q in (32,64,128):
       for k in (1,2,4,8,16,32):
          for scheme in ('snap','raw','periodic','pack'):
             if scheme in ('snap','raw') and k>1:continue
             if scheme=='periodic' and k==1:continue
             for s in ([0] if scheme=='snap' else [len(cfg.lengths)] if scheme=='raw' else range(len(cfg.lengths))):
               v=chart(cfg,q,k,s,scheme)
               groups=(q+k-2)//k+1
               reg_mux=(groups-1)*v[8]
               regdepth=bits(groups) if v[8] else 0
               totaldepth=regdepth+v[-1]
               if scheme=='periodic':
                  A=k-1 if not cfg.variable else cfg.maximum*(k-1)
                  D=q-1 if not cfg.variable else cfg.maximum*(q-1)
                  G=cfg.maximum*(k-1)
                  long=max(regdepth+bits(A+1),bits(D+1)+1)+max(bits(1+2*math.ceil(G/w)) for z in cfg.widths[s:] for w in z)
                  totaldepth=max(v[14],long)
               yield v+[reg_mux+v[12],totaldepth]
def main():
   with Path('residue_buffers.csv').open('w') as f:
      out=csv.writer(f);out.writerow('shape scheme Q K short_count short_bits common_raw additional row_bits average_write_bits raw_taps xor2 mux2 and2 short_depth long_depth worst_depth reg_mux reg_depth'.split())
      old=c.barrel
      c.barrel=ordered
      for v in rows():
         out.writerow(v)
         if v[0]=='ng28' and v[2]==128 and (v[1] in ('snap','raw') or v[3]==8 and v[4] in [17,23] or v[3]==16 and v[4]==20):
            print(*v)
      c.barrel=old
if __name__=='__main__':main()
