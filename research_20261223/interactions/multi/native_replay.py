"""Compare normalized timing records without retaining huge temporary logs."""
import csv,hashlib,os,select,subprocess,sys,time
from pathlib import Path
here=Path(__file__).resolve().parent
d=here/'.tmp'
sys.dont_write_bytecode=True
sys.path.insert(0,str(here.parents[1]/'audit'))
from cbp_probe import COLS
def run(sample,crack,mode):
    path=d/(sample+'.gz');sha=hashlib.sha256(path.read_bytes()).hexdigest()
    fifo=d/'timing.bin'
    os.mkfifo(fifo,0o600)
    env=dict(os.environ,RECORD_TIMING='1',CRACK=str(crack),MULTI=str(mode),TARGET='0',TARGET_ORACLE='0',CHECKPOINTS='0')
    mapping=bytes([32 if 32<=i<64 else i for i in range(256)])
    try:
        with (d/'native.log').open('wb') as log,open(fifo,'rb',buffering=0,opener=lambda p,f:os.open(p,f|os.O_NONBLOCK)) as data:
            proc=subprocess.Popen([d/'large/probe',path],cwd=d,stdout=log,stderr=log,env=env)
            fd=data.fileno();raw=hashlib.sha256();norm=hashlib.sha256()
            tail=b'';count=0
            start=time.monotonic()
            while True:
                if time.monotonic()-start>90:
                    proc.kill();proc.wait();raise RuntimeError('timeout')
                if not select.select([fd],[],[],1)[0]:
                    if proc.poll() is not None:break
                    continue
                part=os.read(fd,1<<18)
                if not part:
                    if count or proc.poll() is not None:break
                    continue
                raw.update(part)
                part=tail+part
                stop=len(part)//56*56
                tail=part[stop:]
                data_norm=bytearray(part[:stop])
                for off in range(8,12):data_norm[off::56]=data_norm[off::56].translate(mapping)
                norm.update(data_norm)
                count+=stop//56
            result=proc.wait(timeout=5)
        text=(d/'native.log').read_text()
        if result:raise RuntimeError(text[-1000:])
        def fields(tag):
            row,=[r for r in text.splitlines() if r.startswith(tag+' ')]
            return list(map(int,row.split()[1:]))
        audit=fields('WINDOW_AUDIT');numbers=fields('MULTI')
        assert count==numbers[0] and not tail and audit[0]==1164021
        print(sample,crack,mode,count,audit[3],norm.hexdigest()[:12],flush=True)
        return [sample,crack,mode,sha,raw.hexdigest(),norm.hexdigest(),*numbers,*audit]
    finally:fifo.unlink()
def main():
    with (here/'native_replay.csv.tmp').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['name','crack','mode','sha','raw','norm','uops','aliased','earlier','later','wait','maxfix','maxwait']+COLS)
        for crack in [2,1]:
            for mode in [0,6]:
                a,b=(run(name,crack,mode) for name in ['inplace','fresh'])
                w.writerow(a);w.writerow(b);f.flush()
                assert a[4]!=b[4]
                assert (a[5]==b[5])==(mode==6 or crack==1)
    (here/'native_replay.csv.tmp').replace(here/'native_replay.csv')
if __name__=='__main__':main()
