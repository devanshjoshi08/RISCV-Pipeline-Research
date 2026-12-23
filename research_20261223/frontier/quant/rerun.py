"""Replay the screens in file order with one worker; optionally verify archived rows."""
from pathlib import Path
import subprocess,csv,re,sys,io

def collect(patterns,out):
    paths=sorted(p for p in Path('.').glob('*.csv') if any(re.fullmatch(pattern,p.stem) for pattern in patterns))
    assert paths
    with open(out,'w') as f:
        h=paths[0].read_text().splitlines()[0]
        f.write('run,'+h+'\n')
        for p in paths:
            lines=p.read_text().splitlines()
            assert lines[0]==h
            for line in lines[1:]: f.write(p.stem+','+line+'\n')
    rows=Path(out).read_text().splitlines()
    for p in paths:
        old=p.read_text()
        reconstructed='\n'.join(line.split(',',1)[1] for line in rows if line.split(',',1)[0] in ('run',p.stem))+'\n'
        assert old==reconstructed
    # Only consolidate newly created pilot CSVs after byte-for-byte round-trip.
    for p in paths:p.unlink()
def check(file):
    d={}
    with open(file) as f:
        src=f.read().splitlines(); h=src[0].split(',',1)[1]
        for line in src[1:]:
            key,row=line.split(',',1)
            d.setdefault(key,[h]).append(row)
    for key,lines in d.items():
        args=next(csv.DictReader(lines))
        if file=='awq_trials.csv':
            cmd=['./trial',args['fan']]
            panel=['python3','panel.py']
        else:
            panel=['python3','bf16.py','panel']
            if file=='bf_trials.csv':
                cmd=['./stream',args['d'],args['m']]
            elif file=='joint_trials.csv':
                cmd=['./joint']+[args[k]for k in ('w','t','d','group','seed','sub')]
            else:
                cmd=['./direct']+[args[k]for k in ('t','d','group','sub','mode','seed')]
        print(key,*cmd,flush=True)
        out=subprocess.check_output(cmd,input=subprocess.check_output(panel)).decode().splitlines()
        assert out==lines,(key,'Exact CSV mismatch, check libc++ random shuffle implementation.')
if __name__=='__main__':
    if sys.argv[1:] and sys.argv[1]=='collect':
        collect([r'trial\d+'],'awq_trials.csv')
        collect([r'bf\d+\.\d+'],'bf_trials.csv')
        collect([r'(wire|joint)\d+\.\d+',r'adapt\d+'],'joint_trials.csv')
        collect([r'(dir|fold|foldalt|dual|mesh)\d+\.\d+'],'direct_trials.csv')
    else:
        for f in sys.argv[1:] or ('awq_trials.csv','bf_trials.csv','joint_trials.csv','direct_trials.csv'):check(f)
