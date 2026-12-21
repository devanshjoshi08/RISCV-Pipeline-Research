"""Extend the matched window experiment. Modes 0,1,2 must replay exactly."""
import sys,subprocess
from pathlib import Path
root=Path(sys.argv[1])
subprocess.run([sys.executable,'-B',Path(__file__).resolve().parent.parent/'window/matched.py',root],check=True)
p=root/'src/TagePredictor.sv'
s=p.read_text()
assert s.count('tc_window>2')==1
s=s.replace('tc_window>2','tc_window>6')
for w in (4,8,16):
    for port in ('pred','write'):
        h='IN_'+port+'History'
        old=f"""automatic logic both=(tc_window==1) ? ({h}[{w-1}:0]=={h}[{2*w-1}:{w}]) : {h}[{w}];
            {port}Tags[i][8] ^= both;
            {port}Hashes[i][7] ^= both;"""
        new=f"""automatic logic eq=({h}[{w-1}:0]=={h}[{2*w-1}:{w}]);
            automatic logic prev={h}[{w}];
            automatic logic delta={h}[0] ^ {h}[1];
            {port}Tags[i][8] ^= tc_window==4 ? 1'b0 : tc_window==2 ? prev : tc_window==6 ? delta : eq;
            {port}Hashes[i][7] ^= tc_window==3 ? 1'b0 : (tc_window==2 || tc_window==5) ? prev : tc_window==6 ? delta : eq;"""
        assert s.count(old)==1
        s=s.replace(old,new)
p.write_text(s)
