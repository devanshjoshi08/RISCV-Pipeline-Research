"""Compare relocated images and count branches using a second emulator run."""
import csv,re,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'e12'))
from count_reference import reference
if not __debug__:raise ValueError('Enable checks')
baseline,path=[Path(x).resolve() for x in sys.argv[1:3]]
pad=int(sys.argv[3])
def read(d):
    with (d/'reference.csv').open() as f:return {r['program']:r for r in csv.DictReader(f)}
def address(d,name):
    text=subprocess.check_output(['riscv64-elf-nm',d/(name+'.elf')],text=True)
    return int(re.search(r'^([0-9a-f]+) [Tt] benchmark_body\b',text,re.M)[1],16)
def gprs(r):return [int(x,16) for x in r['x0_through_x31'].split()]
old=read(baseline)
new=read(path)
assert old.keys()==new.keys()
with (path/'branches.csv').open('w',newline='') as f:
    writer=None
    for p,r in new.items():
        regs,b=reference(path/(p+'.hex'))
        a=address(baseline,p)
        x=address(path,p)
        assert x-a==pad and r['body_instructions']==old[p]['body_instructions']
        assert regs==gprs(r) and regs[10]==0x600d0001 and int(r['corrupt_a0'],16)==0
        assert b['instructions']==int(r['instructions']) and b['sha256']
        diff=[i for i in range(32) if gprs(old[p])[i]!=regs[i]]
        print(p,pad,hex(a),hex(x),'instruction delta',int(r['instructions'])-int(old[p]['instructions']),'changed registers',diff)
        if writer is None:
            writer=csv.DictWriter(f,fieldnames=list(b),lineterminator='\n')
            writer.writeheader()
        writer.writerow(b)
