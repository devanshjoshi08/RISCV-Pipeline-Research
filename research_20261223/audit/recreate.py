"""Reconstruct late-draft states in private files only; identical archived targets required."""
from pathlib import Path
import os,subprocess,tempfile,hashlib,csv
here=Path(__file__).resolve().parent
src=(here.parent/'frontier/select').resolve()
os.environ['VECLIB_MAXIMUM_THREADS']='1'
out=csv.writer(__import__('sys').stdout,lineterminator='\n')
out.writerow(['model','size','target_sha256','penultimate_sha256'])
for model in ['smol','qwen']:
    root=src/'cache'
    build=root if model=='smol' else root/'qbuild'
    archive=root/f'{model}.latebinary.tree'
    with tempfile.TemporaryDirectory(dir=here)as d:
        d=Path(d)
        code=(build/'late.cc').read_text()
        key='    auto h=std::move(mid);'
        assert code.count(key)==1
        code=code.replace(key,'''    auto hpen=norm(mid,final);
'''+key)
        key='    ofstream f(path,ios::binary);'
        assert code.count(key)==1
        code=code.replace(key,f'''    ofstream f("{d/'check.tree'}",ios::binary);
    ofstream draft("{d/'pen.f32'}",ios::binary);assert(draft);
''')
        key='       for(int u:ids[i]){'
        assert code.count(key)==1
        code=code.replace(key,key+'\n          draft.write((char*)(hpen.data()+u*D),4*D);')
        source=d/'recreate.cc';source.write_text(code)
        subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-Wno-deprecated-declarations','-I'+str(src if model=='smol' else build),source,'-framework','Accelerate','-o',d/'probe'],check=True,cwd=here)
        subprocess.run([d/'probe','binary'],check=True,cwd=src)
        assert archive.read_bytes()==(d/'check.tree').read_bytes()
        data=(d/'pen.f32').read_bytes()
        assert len(data)==16*63*(576 if model=='smol'else 896)*4
        (here/f'draft_state_{model}.f32').write_bytes(data)
        out.writerow([model,len(data),hashlib.sha256(archive.read_bytes()).hexdigest(),hashlib.sha256(data).hexdigest()])
