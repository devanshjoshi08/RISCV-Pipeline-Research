"""Single-PC falsification after the two changed load sites were identified."""
from ligra_test import *
from collections import Counter
import struct
PAIRS={0x55555555c4ed:(4,47),0x55555555c4e6:(7,53)}
def main():
    out=csv.DictWriter(sys.stdout,fieldnames=['mode','instant','instructions','cycles']+META+['trace_hash','events'],lineterminator='\n');out.writeheader()
    ref=next(q for q in csv.DictReader((HERE/'ligra_test.csv').open()) if q['mode']=='raw' and q['instant']=='1')
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d);exe=staged(t);source(t)
        x=(t/'raw.trace').read_bytes();y=(t/'byte.trace').read_bytes()
        changed=Counter()
        for i in range(0,len(x),64):
            if x[i+32:i+40]!=bytes(8) and x[i+12:i+16]!=y[i+12:i+16]:
                pc=struct.unpack_from('<Q',x,i)[0]
                for a,b in zip(x[i+12:i+16],y[i+12:i+16]):
                    if a!=b:changed[pc,a,b]+=1
        print('changed PCs over prefix and tail',[(hex(pc),a,b,n)for (pc,a,b),n in changed.items()],file=sys.stderr)
        for pc,(src,dst) in PAIRS.items():
            z=bytearray(x)
            c=0
            for i in range(0,len(x),64):
                if struct.unpack_from('<Q',x,i)[0]==pc:
                    for j in range(i+12,i+16):
                        if x[j]==src and y[j]==dst:z[j]=dst;c+=1
            assert c==changed[pc,src,dst]
            path=t/'hybrid.trace';path.write_bytes(z);r=run_one(exe,t,path,hex(pc),True)
            assert all(str(r[k])==ref[k]for k in ('first','common_misses','common_branches','miss_hash','branch_hash'))
            print(hex(pc),c,r['cycles'],file=sys.stderr,flush=True);out.writerow(r);sys.stdout.flush()
if __name__=='__main__':main()
