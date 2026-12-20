"""Audit retirement and service streams in original order against RV32."""
from pathlib import Path
from collections import Counter,defaultdict
import sys,struct,csv
if not __debug__:raise ValueError('checks required')
obs,trace,out=[Path(x) for x in sys.argv[1:4]]
out.mkdir()
by={}
allpcs=[]
def sat(v,t):return min(3,v+1) if t else max(0,v-1)
def total(rows):
    return [sum(col) for col in zip(*rows)]
for d in sorted(obs.iterdir()):
    name=d.name
    lines=(d/'sim.log').read_text().splitlines()
    stream=list(struct.iter_unpack('<IIB',(trace/(name+'.br')).read_bytes()))
    ys=iter(stream)
    pcs=defaultdict(lambda:[0]*11)
    loc=[2]*512; glob=[2]*1024; sel=[1]*512; cnt=0
    writer=[None]*512
    changed=0; other=0; last=0; foreign=0
    h=0
    for line in lines:
        if line.startswith('B18 '):
            clk,sid,pc,hist,pair,pred,y,bad=map(int,line.split()[1:])
            a,pos,t=next(ys)
            assert (pc,y)==(a,t),(name,a,t,pc,y)
            l=pair&1;g=pair>>1
            row=pcs[pc]
            for j,value in enumerate([1,y,l!=y,g!=y,pred!=y,l!=g,(l!=g and pred!=y),l==g!=pred,hist!=h,(hist!=h and pred!=y),y!=pred and l==g==y]):
                row[j]+=value
            h=(h*2+y)&1023
        if line.startswith('T18 '):
            clk,pc,hist,pair,y,l,g,s=map(int,line.split()[1:])
            ix=pc>>2&511
            ig=pc>>2&1023^hist
            assert (loc[ix],glob[ig],sel[ix])==(l,g,s)
            loc[ix]=sat(l,y);glob[ig]=sat(g,y);cnt+=1
            if pair in (1,2):
                if writer[ix] not in (None,pc):foreign+=1
                writer[ix]=pc
                sel[ix]=sat(s,(pair>>1)==y)
                changed+=s//2!=sel[ix]//2
    assert next(ys,None) is None
    row=total(pcs.values())
    r=next(line for line in lines if line.startswith('RETIRE_STATS')).split()
    assert [row[0],row[4]]==list(map(int,r[1:3]))
    assert cnt==int(next(line for line in lines if line.startswith('HYBRID_STATS')).split()[1])
    by[name]=[name,*row,cnt,changed,foreign]
    for pc,r in sorted(pcs.items()):allpcs.append([name,pc,*r])
    print(name,'PC,global,chosen misses',*row[2:5],'vs global',row[4]-row[3],'history differences',row[8],'foreign chooser writes',foreign)
    for pc,s in sorted(pcs.items(),key=lambda p:abs(p[1][4]-p[1][3]),reverse=True)[:2]:
        print(hex(pc),*s)
header='program count taken pc_miss global_miss pred_miss disagree wrong_among_disagree overridden_agreement history_diff history_diff_miss lost_agreement'.split()
for filename,fields,rows in [('programs',header+['service_count','selector_changes','selector_cross_pc'],by.values()),('sites',header[:1]+['address']+header[1:],allpcs)]:
    with (out/(filename+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(fields);w.writerows(rows)
