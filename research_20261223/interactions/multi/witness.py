"""Eight generated trace records exercise independent CBP25 split hazards."""
from pathlib import Path
import csv,gzip,os,struct,subprocess,sys,tempfile
here=Path(__file__).resolve().parent

def records():
    # Fixed-width raw layout, source/output IDs, then all raw output words.
    for i,(kind,src,dst,addr,size) in enumerate([
        (0,[5],[(6,0xC000)],0,0),
        (1,[6],[(6,0x123),(7,0x345)],0xC000,16),
        (6,[44],[(33,0x991,0)],0,0),
        (1,[1],[(32,0x100,0),(33,0x200,0)],0xD000,16),
        (6,[33],[(34,0x300,0)],0,0),
        (6,[34,37],[(34,0x400,0x500)],0,0),
        (1,[2],[(38,0x600,0),(39,0x700,0x800)],0xE000,32),
        (6,[39],[(40,0x900,0)],0,0),
    ]):
        yield struct.pack('<QB',0x4000+i*4,kind)
        if kind==1:yield struct.pack('<QBB',addr,size,0)
        yield bytes([len(src),*src,len(dst),*[x[0] for x in dst]])
        for x in dst:
            for val in x[1:]:yield struct.pack('<Q',val)

def main():
    with tempfile.TemporaryDirectory(dir=here/'.tmp') as d:
        d=Path(d)
        sample=d/'synthetic.gz'
        sample.write_bytes(gzip.compress(b''.join(records()),mtime=0))
        check=subprocess.check_output([here/'probe',sample,'synthetic','8'],text=True)
        raw=list(csv.DictReader(check.splitlines()))
        for col,count in {'dropOutput':1,'selfGprBase':1,'selfAlu':1,'missingBytes':2,'knownLow':1,'dropHigh':1}.items():
            assert sum(int(r[col]) for r in raw)==count,(col,raw)
        writer=csv.writer(sys.stdout,lineterminator='\n')
        writer.writerow(['policy','mode','macro','piece','src','dst','value','ea','size','fetch','ready','issue','done'])
        times={}
        for policy,mode in [(0,0),(0,15),(2,0),(2,7)]:
            env=dict(os.environ,TARGET='0',TARGET_ORACLE='0',CHECKPOINTS='0',RECORD_TIMING='1',MULTI=str(mode),CRACK=str(policy))
            p=subprocess.run([here/'.tmp/large/probe','-d',sample],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            if p.returncode:raise RuntimeError(p.stdout[-2000:])
            by={}
            for pc,bits,ea,val,t,u,charge in struct.iter_unpack('<7Q',(d/'timing.bin').read_bytes()):
                i=(pc-0x4000)//4;piece=(bits>>40)&255;dst=(bits>>24)&255;size=bits>>56
                ready,issue,fetch,done=u>>32,u&0xffffffff,t>>32,t&0xffffffff
                src=[(bits>>k)&255 for k in (0,8,16)]
                row=[policy,mode,i,piece,' '.join(str(x) for x in src if x<255),dst,hex(val),hex(ea),size,fetch,ready,issue,done]
                writer.writerow(row)
                by[i,piece]=row
            times[policy,mode]=by
        a=times[0,0];b=times[0,15]
        assert a[1,1][-3]==a[1,0][-1] and b[1,1][-3]==b[1,0][-3]
        assert a[3,1][5:7]==[32,'0x0'] and b[3,1][5:7]==[33,'0x200']
        assert a[4,0][-3]==a[2,0][-1] and b[4,0][-3]==b[3,1][-1]
        assert a[5,1][-3]==a[5,0][-1] and b[5,1][-3]==b[5,0][-3]
        assert a[6,2][5:7]==[39,'0x700'] and b[6,2][5:7]==[39,'0x800']
        assert sum(x[8] for x in a.values() if x[2]==6)==30
        assert sum(x[8] for x in times[2,7].values() if x[2]==6)==32
if __name__=='__main__':main()
