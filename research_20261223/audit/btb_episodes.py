"""Audit full records of an observed recurring privileged-address sequence.

Independent of the BTB decoder. Compare all register/PC words byte-for-byte.
The two anchors and the 856-instruction length were discovered in this data.
This is a retrospective concentration diagnostic, not a detector design.
"""
import csv,gzip,hashlib,struct,sys
from collections import Counter
from pathlib import Path
H=Path(__file__).resolve().parent
S=H.parent/'scratch/traces/server'
start,end=(struct.pack('<Q',w) for w in (0xffffffff818011b0,0xffffffff81800ae7))
lens=856;length=lens*64
def windows(path,n):
    with gzip.open(path,'rb') as stream:
        left=n+1;pos=0;buf=b''
        while left:
            chunk=stream.read(min(16384,left)*64)
            if not chunk:raise ValueError(path)
            left-=len(chunk)//64;buf+=chunk
            head=0
            while True:
                i=buf.find(start,head)
                if i<0 or i+length+64>len(buf):break
                head=i+1
                if i%64 or pos+i//64+lens<=500000:continue
                if buf[i+length:i+length+8]==start and buf[i+length-64:i+length-56]==end:
                    yield pos+i//64,buf[i:i+length]
            move=max(0,len(buf)-length)
            pos+=move//64;buf=buf[move:]
def compact(x,w):return b''.join(x[i:i+w] for i in range(0,length,64))
def main():
    digest=lambda x:hashlib.sha256(x).hexdigest()
    refs=list(csv.DictReader((H/'btb_audit.csv').open()))
    exemplar=None;seen=set();out=None
    expected={r['name']:r for r in refs if r['mode']=='base' and r['policy']=='2' and r['kernel']=='1'}
    for rec in csv.DictReader((H.parent/'inputs/server_prefix.csv').open()):
        name=rec['name'];base=expected[name]
        if not int(base['entry_ct']):continue
        path=S/rec['path']
        if digest(path.read_bytes())!=rec['sha256']:raise ValueError(path)
        counts=Counter();matches=Counter();delta=Counter();common=Counter();last=-1
        for i,x in windows(path,int(base['instructions'])):
            if exemplar is None:
                exemplar=x
                pc=compact(x,8);reg=compact(x,16)
                memory=tuple(struct.unpack_from('<Q',x,k)[0] for k in range(0,length,8) if k%64>=16)
                loads=sum(1 for k,a in enumerate(memory) if k%6>=2 and a)
                stores=sum(1 for k,a in enumerate(memory) if k%6<2 and a)
            h=digest(x)
            if h not in counts:
                matches[h]=(compact(x,8)==pc,compact(x,16)==reg,x==exemplar)
            counts[h]+=1
            if h in seen:common[h]+=1
            if last>=0:delta[i-last]+=1
            last=i
        seen.update(counts)
        eq=lambda k:sum(v for h,v in counts.items() if matches[h][k])
        n=sum(counts.values())
        if n!=int(base['entry_ct856']):raise ValueError((name,n,base['entry_ct856']))
        row=dict(trace=name,occurrences=n,same_pc=eq(0),same_reg_pc=eq(1),same_record=eq(2),
                 unique_record_hashes=len(counts),max_repeats=max(counts.values(),default=0),
                 earlier_file_record_matches=sum(common.values()),back_to_back=delta[lens],
                 exemplar_pc_sha256=digest(pc),exemplar_full_sha256=digest(exemplar),
                 exemplar_loads=loads,exemplar_stores=stores)
        if out is None:
            out=csv.DictWriter(sys.stdout,fieldnames=list(row),lineterminator='\n');out.writeheader()
        out.writerow(row)
if __name__=='__main__':main()
