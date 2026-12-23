"""Analytic folded-history checkpoint payload screen. Does not include training, control, GHR or path state."""
import math,csv,sys
SHAPES={
 'xs_v2r2a':[(8,(8,8,7)),(13,(11,8,7)),(32,(11,8,7)),(119,(11,8,7))],
 'cbp192':[(int(6*500**(k/17)+.5),(11,10,9) if k<6 else (11,14,13)) for k in range(18)]
}
def bits(shape):
 return sum(sum(widths) for _,widths in shape)
def independent(shape):
 # Independent XOR outputs as an optimistic linear encoding of one full snapshot, no prior GHR access.
 basis={}
 for m,widths in shape:
  for w in widths:
   for i in range(w):
    row=sum(1<<x for x in range(i,m,w))
    while row:
     k=row.bit_length()-1
     if k in basis:row^=basis[k]
     else:basis[k]=row;break
 return len(basis)
def boundary(shape,B):
 # Raw GHR positions needed from anchor to recover any head through +B-1 shifts.
 return len({m-i for m,_ in shape for i in range(B-1) if m>i})
def screen():
 out=csv.writer(sys.stdout,lineterminator='\n')
 out.writerow('shape,slots,max_shift,chunk,fold_bits,rank,boundary,rows,raw_B,rank_B,sparse_B,read_bits,save_vs_raw_pct,chunks_pct_of_pred'.split(','))
 for name,s in SHAPES.items():
  predictor_bits=192*8192 if name=='cbp192' else 4096*2+4*4096*13
  shift=3 if name=='cbp192' else 2
  c=bits(s);r=independent(s)
  for events in (32,64,128):
   for B in (4,8,16,32,64):
    n=1+math.ceil((events-1)*shift/B)
    cross=boundary(s,B)
    read=c+cross+B-1
    total=n*read
    out.writerow([name,events,shift,B,c,r,cross,n,events*c/8,events*r/8,total/8,read,round((1-total/(events*c))*100,2),round(100*total/predictor_bits,3)])
if __name__=='__main__':screen()
