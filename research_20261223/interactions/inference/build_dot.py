import pathlib,subprocess,hashlib,sys,base64,json,csv
sys.path.insert(0,'deps')
from elftools.elf.elffile import ELFFile
P=pathlib.Path
revision='1b7fc2e968acd728a254926a97e673ce375e0942'
def source(basename,blob):
    p=P('src/ggml')/basename
    if not p.exists():
        url='https://api.github.com/repos/ggml-org/ggml/git/blobs/'+blob
        p.parent.mkdir(parents=True,exist_ok=True)
        rel=basename if basename=='LICENSE' else 'src/ggml-cpu/'+basename
        direct=f'https://raw.githubusercontent.com/ggml-org/ggml/{revision}/'+rel
        try: content=subprocess.check_output(['curl','--max-time','15','--retry','1','-fsSL',direct])
        except subprocess.CalledProcessError:
            data=json.loads(subprocess.check_output(['curl','--max-time','30','--retry','2','-fsSL',url]))
            content=base64.b64decode(data['content'])
        p.write_bytes(content)
    if subprocess.check_output(['git','hash-object',p],text=True).strip()!=blob:raise ValueError(basename)
    return p.read_text().splitlines()
def span(lines,start,end):
    return '\n'.join(lines[start-1:end])+'\n'
source('LICENSE','e7dca554bcb802f98408383a864404e3aa4eacca')
vec=source('vec.cpp','2d771b76da173a93c5c7b597c388d21ba92a351d')
simd=source('simd-mappings.h','8d45afa84f4c3ec8fb4848f11e690dfb2528def8')
P('build').mkdir(exist_ok=True)
rows=[]
for half in (0,1):
    header=span(simd,364,476)+span(simd,1356,1386)
    body=span(vec,262,374) if half else span(vec,11,135)
    generated=header+'\nstatic __attribute__((noinline)) '+body
    P('build/dot_body.inc').write_text(generated)
    base=P('build')/f'dot_{half}'
    obj=base.with_suffix('.o')
    subprocess.run(['clang','-target','aarch64-none-elf','-march=armv8-a','-O3','-ffreestanding','-fno-builtin','-Ibuild',f'-DHALF={half}','-c','dot.c','-o',obj],check=True)
    with obj.open('rb') as f:
        ef=ELFFile(f);text=ef.get_section_by_name('.text').data()
        if ef.get_section_by_name('.rela.text'):raise RuntimeError('unresolved relocation')
        addr=ef.get_section_by_name('.symtab').get_symbol_by_name('entry')[0]['st_value']
        if addr!=0:raise RuntimeError('unexpected entry placement')
    base.with_suffix('.bin').write_bytes(text)
    rows.append((half,len(text),hashlib.sha256(text).hexdigest()))
with open('dot_hashes.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(('half','bytes','sha256'));w.writerows(rows)
