"""Download and authenticate the public FP32 MDLM OpenWebText tensor file. No remote code."""
import subprocess as sp, json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'scratch'/'order'
root.mkdir(parents=True,exist_ok=True)
base='https://huggingface.co/kuleshov-group/mdlm-owt/resolve/d0958fa851335ece6c15260ce0025f030673c0fb/'
sha='47149e73f7552f39ea9776dbe74d925d25237bcf2ed2e2ec03cdff9d51c82aa4'
size=678522728
def fetch(f,p,*opts):
    temp=p.with_suffix('.partial')
    sp.run(['curl','-fsSL','--connect-timeout','10','--max-time','120','--retry','2',*opts,base+f,'-o',str(temp)],check=True)
    temp.replace(p)
for name in ['config.json']:
    p=root/name
    if not p.exists():fetch(name,p,'--max-filesize','12000000')
    json.loads(p.read_bytes())
    print(name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
tok=root/'tokenizer.json'
if not tok.exists():
    sp.run(['curl','-fsSL','--max-time','30','--retry','2','--max-filesize','8000000','https://huggingface.co/openai-community/gpt2/resolve/607a30d783dfa663caf39e06633721c8d4cfcd7e/tokenizer.json','-o',str(tok)],check=True)
json.loads(tok.read_bytes())
print('tokenizer.json',tok.stat().st_size,hashlib.sha256(tok.read_bytes()).hexdigest(),flush=True)
f='model.safetensors' 
p=root/f;q=root/'downloading'
if not p.exists():
    while (q.stat().st_size if q.exists() else 0)<size:
        lo=q.stat().st_size if q.exists() else 0;hi=min(size,lo+64*1024**2)
        chunk=root/'chunk'
        fetch(f,chunk,'--range',f'{lo}-{hi-1}','--max-filesize',str(hi-lo))
        assert chunk.stat().st_size==hi-lo
        with q.open('ab') as target:target.write(chunk.read_bytes())
        chunk.unlink()
        print('retrieved',hi,'of',size,flush=True)
    with q.open('rb') as h:assert hashlib.file_digest(h,'sha256').hexdigest()==sha
    q.replace(p)
else:
    with p.open('rb') as h:assert hashlib.file_digest(h,'sha256').hexdigest()==sha
print(f,size,sha)
