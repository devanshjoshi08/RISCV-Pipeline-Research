"""Check archived inputs offline or re-derive counts, fixtures and ELF hashes from scratch."""
import argparse
from pathlib import Path
import csv
import hashlib
import sys

import corpus

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE=Path(__file__).resolve().parent
SHARED=HERE.parents[1]/'second'
sys.path.insert(0,str(SHARED/'newapps'))
import importlib.util
spec=importlib.util.spec_from_file_location('shared_qa',SHARED/'newapps/qa.py')
shared=importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)
shared.KERNELS=corpus.ENTRY
sha=shared.audit.sha
table=shared.audit.table
def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',nargs='?',type=Path)
    ap.add_argument('--second',type=Path,help='Compare independent build artifacts')
    ap.add_argument('--snapshot',action='store_true',help='Generate tables in the scratch batch')
    args=ap.parse_args()
    if (args.second or args.snapshot) and not args.root:
        ap.error('provide a scratch root for --second or --snapshot')
    if not args.snapshot:
        checks=(HERE/'evidence.sha256').read_text().splitlines()
        seen=set()
        for line in checks:
            dg,f=line.split('  ')
            assert f not in seen and f==Path(f).name and sha(HERE/f)==dg,f
            seen.add(f)
        assert seen=={p.name for p in HERE.iterdir() if p.suffix in ('.c','.h','.csv','.py')}|{'SELECTION.md'}
    src=rows(HERE/'sources.csv')
    assert len(src)==len({(r['program'],r['path']) for r in src})
    assert list(dict.fromkeys(r['program'] for r in src))==list(corpus.SIZES)
    original=[r for cohort in ('inputs','newapps','finalapps') for r in rows(SHARED/cohort/'manifest.csv')]
    assert len(original)==62
    for r in src:
        assert len(bytes.fromhex(r['sha256']))==32 and len(bytes.fromhex(r['revision']))==20
        if args.root:
            assert sha(args.root/'src'/r['program']/Path(r['path']).name)==r['sha256']
    root=args.root
    d=root/'batch' if args.snapshot else HERE
    builds=['manifest','attempts','elf','unicorn']
    if root:
        for name in builds:
            f=name+'.csv'
            assert (d/f).read_bytes()==(root/'batch'/f).read_bytes()
            if args.second:
                assert (d/f).read_bytes()==(args.second/'batch'/f).read_bytes()
    manifest,elf,replay=[table(d/(k+'.csv')) for k in ('manifest','elf','unicorn')]
    assert list(manifest)==list(elf)==list(replay)==list(corpus.SIZES)==list(corpus.ENTRY)
    assert set(manifest).isdisjoint(x['program'] for x in original)
    for field in ('rom_sha256','hex_sha256','trace_sha256'):
        ids={r[field] for r in manifest.values()}
        assert len(ids)==len(manifest) and ids.isdisjoint(x[field] for x in original)
    attempts=rows(d/'attempts.csv')
    assert list(dict.fromkeys(r['program'] for r in attempts))==list(manifest)
    audits,sites=[],[]
    expected={}
    for p,m in manifest.items():
        seq=[r for r in attempts if r['program']==p]
        assert tuple(int(r['requested']) for r in seq)==corpus.SIZES[p][:len(seq)]
        assert all(r['status']=='over_6M' or r['status'].startswith('over_ROM_') for r in seq[:-1])
        if root:
            for r in seq:
                h,data,oracle,units=corpus.generate(root/'src',p,int(r['requested']))
                assert (units,len(data),len(oracle))==tuple(int(r[k]) for k in ('units','input_bytes','oracle_bytes'))
                for name,blob in zip(('fixture','input','oracle'),(h.encode(),data,oracle)):
                    assert hashlib.sha256(blob).hexdigest()==r[name+'_sha256']
        a=expected[p]=seq[-1]
        u=replay[p]
        assert a['status']=='pass' and m['group']=='crossapps'
        assert (a['fault_symbol'],a['clean_a0'],a['fault_a0'])==('answer','600d0001','00000000')
        assert a['instructions']==m['instructions'] and 2_000_000<=int(m['instructions'])<=6_000_000
        assert m['traps']==m['never_written_bytes_read']=='0' and u['misa_adjusted']=='1'
        assert 0<int(u['nonzero_rd'])<int(m['instructions']) and 0<int(u['taken'])<int(u['conditional'])
        for key in ('instructions','conditional','jal_before_goal','jalr_before_goal'):
            assert u[key]==m[key]
        if root:
            assert sha(root/'work'/(p+'.elf'))==elf[p]['elf_sha256']
            if args.second:
                assert sha(args.second/'work'/(p+'.elf'))==elf[p]['elf_sha256']
                for ext in ('rom','hex','trace','regs'):
                    assert sha(args.second/'batch'/(p+'.'+ext))==m[ext+'_sha256']
            row,fs=shared.generate(root,p,m,a,u)
            audits.append(row)
            sites.extend(fs)
            print(p,row,flush=True)
    if root:
        for name,content in [('audit.csv',audits),('sites.csv',sites)]:
            blob=shared.serialize(content)
            if args.snapshot:
                (d/name).write_bytes(blob)
            else:
                assert (d/name).read_bytes()==blob
    audits=table(d/'audit.csv')
    sites=rows(d/'sites.csv')
    assert list(audits)==list(manifest)==list(dict.fromkeys(r['program'] for r in sites))
    for p,m in manifest.items():
        a,au=expected[p],audits[p]
        assert 0<int(au['kernel'])<=int(a['body'])<=int(m['instructions'])
        assert 0<int(au['kernel_cond'])<=int(a['body_cond'])<=int(m['conditional'])
        assert int(au['max_stack'])+int(a['ram_static'])<=131072 and int(a['rom_used'])<=65536
        assert 0<int(a['ram_static'])<=98304
        fs=[r for r in sites if r['program']==p]
        assert len(fs)==len(set(r['pc'] for r in fs))==int(au['sites'])
        assert sum(int(r['count']) for r in fs)==int(m['conditional'])
        assert sum(int(r['taken']) for r in fs)==int(replay[p]['taken'])
        for r in fs:
            pc,w,target=int(r['pc']),int(r['word'],16),int(r['target'])
            assert w&127==0x63 and 4096<=pc<65536 and 4096<=target<65536 and not (pc|target)%4
            imm=((w>>31)<<12)|((w>>20)&2016)|((w>>7)&30)|((w&128)<<4)
            assert target==pc+shared.sign(imm,13) and target!=pc+4
            assert 0<=int(r['taken'])<=int(r['count']) and int(r['count'])>0
    print('Verified',len(manifest),'programs,',sum(int(r['instructions']) for r in manifest.values()),
          'instructions,',sum(int(r['conditional']) for r in manifest.values()),'conditionals,',
          len(sites),'static program/PC pairs')
if __name__=='__main__':
    main()
