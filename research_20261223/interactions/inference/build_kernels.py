"""Cross-compile freestanding AArch64 assembly, reject unresolved calls and load only .text."""
import csv,pathlib,subprocess,sys,re,hashlib
sys.path.insert(0,'deps')
from elftools.elf.elffile import ELFFile
P=pathlib.Path
P('build').mkdir(exist_ok=True)
rows=[]
for x in csv.DictReader(open('xnnpack.csv')):
    p=P(x['local'])
    if p.suffix!='.S':continue
    if hashlib.sha256(p.read_bytes()).hexdigest()!=x['sha256']:raise ValueError(p)
    m,n=re.search(r'gemm-(\d+)x(\d+)-',p.name).groups()
    for panel in (0,1):
        base=P('build')/f'kernel_{m}x{n}_{panel}'
        obj=base.with_suffix('.o')
        subprocess.run(['clang','-target','aarch64-none-elf','-I','src',f'-DMR={m}',f'-DNR={n}',f'-DPANEL_FIRST={panel}',f'-DKERNEL="{p}"','-c','driver.S','-o',obj],check=True)
        with obj.open('rb') as stream:
            ef=ELFFile(stream)
            assert not ef.get_section_by_name('.rela.text')
            text=ef.get_section_by_name('.text').data()
            symbols=ef.get_section_by_name('.symtab')
            assert symbols.get_symbol_by_name('entry')[0]['st_value']==0
            off=[x['st_value'] for x in symbols.iter_symbols() if x.name.startswith('xnn_f32')][0]
            base.with_suffix('.bin').write_bytes(text)
            rows.append((m,n,panel,len(text),off,hashlib.sha256(text).hexdigest()))
with open('kernel_hashes.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(('mr','nr','panel','size','entry','sha256'));w.writerows(rows)
