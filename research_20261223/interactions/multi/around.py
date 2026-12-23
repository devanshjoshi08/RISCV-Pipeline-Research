from pathlib import Path
import gzip,struct,sys
root=Path(__file__).resolve().parents[2]
def read(f):
    pc,k=struct.unpack('<QB',f.read(9))
    mem=''
    if k in [1,2]:
        addr,size,base=struct.unpack('<QBB',f.read(10))
        if k==2:f.read(1)
        mem=str(size)+'B'+('+' if base else '')
    if k in [3,4,5,9,10,11]:
        taken=f.read(1)[0]
        if taken:mem=hex(struct.unpack('<Q',f.read(8))[0])
    src=f.read(f.read(1)[0]);dst=f.read(f.read(1)[0])
    for x in dst:f.read(16 if 32<=x<64 else 8)
    def reg(x):return 'v'+str(x-32) if 32<=x<64 else 'x'+str(x)
    return pc,k,','.join(map(reg,dst)),','.join(map(reg,src)),mem
if __name__=='__main__':
    name,pc,n=sys.argv[1:4];want=int(pc,0);n=int(n);remaining=-1
    with gzip.open(root/'scratch/traces/cbp'/(name+'.gz'),'rb') as f:
        for i in range(2400000):
            addr,k,dst,src,mem=read(f)
            if remaining<0 and addr==want:remaining=n
            if remaining>0:
                print(i,hex(addr),k,dst,'<-',src,mem)
                remaining-=1
                if not remaining:break
