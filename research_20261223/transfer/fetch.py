"""Download and authenticate the public FP32 Parler Tiny tensor file. No remote code."""
import subprocess as sp, json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'scratch'/'parler'
root.mkdir(parents=True,exist_ok=True)
base='https://huggingface.co/parler-tts/parler-tts-tiny-v1/resolve/fe1bd939bb05464d39a76e20cf8a35d4e6885571/'
sha='2e549192e0ef60cc2627cbd9d2c54ef0985ded3576d8ae7bf8744267cd6d2427'
size=1266301840
def fetch(f,p,*opts):
    temp=p.with_suffix('.partial')
    sp.run(['curl','-fsSL','--connect-timeout','10','--max-time','120','--retry','2',*opts,base+f,'-o',str(temp)],check=True)
    temp.replace(p)
for name in ['config.json','generation_config.json','tokenizer.json','tokenizer_config.json','special_tokens_map.json']:
    p=root/name
    if not p.exists():fetch(name,p,'--max-filesize','12000000')
    json.loads(p.read_bytes())
    print(name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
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
