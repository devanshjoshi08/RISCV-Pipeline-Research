"""Extract relocatable kernel bytes and verify the final executable is identical."""
import csv,hashlib,re,struct,subprocess
from pathlib import Path
from assemble import here,rows
def read(path):
    stdout=lambda *args:subprocess.check_output(list(args)+[str(path)],text=True)
    bases={s.split()[-1]:int(s.split()[0],16) for s in stdout('nm','-n').splitlines() if s.strip().split()[-1:] in [['_neon_inplace'],['_neon_fresh']]}
    codes={}
    for line in stdout('otool','-s','__TEXT','__text').splitlines():
        v=line.split()
        if len(v)>1 and re.fullmatch('[a-fA-F0-9]{16}',v[0]):
            for j,word in enumerate(v[1:]):codes[int(v[0],16)+4*j]=int(word,16)
    named={}
    for line in stdout('otool','-tvV').splitlines():
        m=re.match(r'^([a-fA-F\d]{16})\s+(.*)',line)
        if m:named[int(m[1],16)]=m[2].replace('\t',' ')
    out=[]
    for fresh in (False,True):
        key='_neon_'+('fresh' if fresh else 'inplace')
        start=bases[key]
        assert not start%4096
        source=[r for r in rows(fresh) if not r.startswith('.') and not r.endswith(':')]
        assert len(source)==215
        for n,line in enumerate(source):
            addr=start+4*n
            text=named[addr]
            assert line.split()[0]==text.split()[0].split('.')[0],(line,text)
            out.append([key,hex(4*n),f'{codes[addr]:08x}',text])
    return out
def main():
    d=here/'.tmp'
    obj=read(d/'kernel.o');elf=read(d/'kernel')
    pack=lambda data:b''.join(struct.pack('<I',int(row[2],16)) for row in data)
    payload=pack(obj)
    assert payload==pack(elf)
    assert sum(a[2]!=b[2] for a,b in zip(obj[:215],obj[215:]))==48
    with (here/'opcodes.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['symbol','offset','word','disassembly'])
        w.writerows(obj)
    (d/'kernel.bin').write_bytes(payload)
    print(hashlib.sha256(payload).hexdigest())
if __name__=='__main__':main()
