"""Offline combinational facts plus optional fresh SAT. No inspection of the future in the updater."""
from pathlib import Path
import os,subprocess,tempfile,gzip,hashlib,sys
assert __debug__
here=Path(__file__).resolve().parent
enc=here.parent/'encoding'
def source():
    ref=(enc/'invariant.sv').read_text()
    f=(enc/'append.svh').read_text()+ref[ref.index('    function automatic logic [7:0] length12'):ref.index('    wire [190:0] next_stream')]
    return (here/'properties.sv').read_text().replace('// REFERENCE',f)
def main():
    b=source().encode()
    sha=hashlib.sha256(b).hexdigest()
    if '--run' in sys.argv:
        with tempfile.TemporaryDirectory() as t:
            Path(t,'all.sv').write_bytes(b)
            cmd='read_verilog -sv all.sv; prep -top properties -flatten; opt -full; sat -verify -prove bad 0'
            run=subprocess.run([os.getenv('YOSYS','yowasp-yosys'),'-Q','-p',cmd],cwd=t,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            if run.returncode:raise RuntimeError(run.stdout[-500:])
            record=sha.encode()+b'\n'+run.stdout
            if '--record' in sys.argv:(here/'sat.log.gz').write_bytes(gzip.compress(record,mtime=0))
    record=gzip.decompress((here/'sat.log.gz').read_bytes())
    assert record.startswith(sha.encode()+b'\n') and record.count(b'SAT proof finished - no model found: SUCCESS!')==1
    # Actual 64-bank TAGE row and adjacent XOR tag contributions, excluding constant PC.
    key=lambda j:(1<<(j%8)) | (((1<<(j%9)) ^ (1<<(((j-1)%64)%9)))<<8)
    images={0}
    for j in range(63,47,-1):
        images|={x^key(j) for x in images}
        assert len(images)==1<<(64-j)
    # Impulse witnesses separate i<=50 by a forced break, i=51..62 by
    # choosing one of two continuation prefixes opposite the common old bit.
    for i in range(63):
        t=63-i
        if t>=13:assert ((t-1)//12)%2 != ((t-13)//12)%2
        else:assert 0<=12-t<i
    worst=0
    for a in range(128):
        for b in range(a+1,128):
            at=next(t for t in range(128) if (max(a-t,0)^max(b-t,0))&1)
            assert at==(0 if (a^b)&1 else a+1)
            worst=max(worst,at)
    assert worst==126
    print('Reachability and coalescence SAT passed. Oldest 16 columns have rank 16.')
    print('All 8128 rich countdown pairs separate within',worst,'steps.')
    print('Row bit 7 classes:',(1<<64)-4096*127,'bits 0 and 7 classes:',1<<64)
if __name__=='__main__':main()
