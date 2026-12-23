"""Bounded prefix extraction for local architectural screening. Partial final records are dropped."""
from pathlib import Path
import subprocess,hashlib,sys,csv,zlib,os,argparse
import shutil
ROOT=Path(__file__).resolve().parents[1]
BIN=ROOT/'scratch/bin'
def unpack(p,limit,width,program):
    if width==64:
        obj=zlib.decompressobj(31)
    else:
        from compression import zstd
        obj=zstd.ZstdDecompressor()
    remain=(limit+1)*width
    proc=subprocess.Popen(program,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    with p.open('rb') as f,proc.stdin as stdin:
        while remain>0:
            if width==512 and obj.eof: obj=zstd.ZstdDecompressor()
            if width==512 and not obj.needs_input: chunk=b''
            else:
                chunk=f.read(65536)
                if not chunk:break
            data=obj.decompress(chunk,min(remain,4194304) if width==512 else remain)
            if width==512 and obj.eof and obj.unused_data: f.seek(-len(obj.unused_data),1)
            stdin.write(data)
            remain-=len(data)
            if width==64 and obj.unconsumed_tail and remain:raise RuntimeError(p)
    line=proc.stdout.read().decode().strip()
    if proc.wait() or not line:raise ValueError(p)
    if int(line.split(',')[1])!=(limit+1)-(remain+width-1)//width-1:raise ValueError((line,remain))
    return line
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('dataset',choices=['spec26','server','gtrace_v2','gtrace_last']);arg.add_argument('--limit',type=int,default=4000000)
    arg.add_argument('--reuse',action='store_true');a=arg.parse_args()
    width=512 if a.dataset=='spec26' else 64
    exe=BIN/'edges'
    BIN.mkdir(exist_ok=True,parents=True)
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra',ROOT/'frontend/edges.cc','-o',exe],check=True)
    folder=ROOT/'scratch/edges'/a.dataset
    folder.mkdir(parents=True,exist_ok=True)
    print('name,instructions,marked,taken,discontinuities,repeat_nontaken,marked_no_ip,ip_unmarked,taken_implicit,direct_target_changes,nt_gaps,explicit,type_changes,static_branches,static_taken,jmp,ijmp,cond,call,icall,ret,other,none,edge_sha256')
    manifest='gtrace_last.csv' if a.dataset=='gtrace_last' else a.dataset+'_prefix.csv'
    for r in csv.DictReader((ROOT/'inputs'/manifest).open()):
        p=ROOT/'scratch/traces'/a.dataset/r['path']
        if hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:raise ValueError(p)
        target=folder/(r['name']+'.edge');memo=folder/(r['name']+'.line')
        key=r['sha256']+str(a.limit)+hashlib.sha256(exe.read_bytes()).hexdigest()
        if a.reuse and target.exists() and memo.exists() and memo.read_text().splitlines()[0]==key:
            line=memo.read_text().splitlines()[1]
        else:
            line=unpack(p,a.limit,width,[exe,r['name'],str(width),target])
            memo.write_text(key+'\n'+line+'\n')
        print(line+','+hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':main()
