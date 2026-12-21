"""Check archived tables offline, optionally rebuilding site counts from reference traces."""
import argparse
import csv
from hashlib import sha256
import importlib.util
from pathlib import Path
import sys

import vectors

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'newapps'
sys.path.insert(0,str(OLD))
spec=importlib.util.spec_from_file_location('previous_qa',OLD/'qa.py')
shared=importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)
audit=shared.audit
KERNELS={
    'fannkuch':['fannkuch'],
    'sieve':['source_main'],
    'sqlend':['sqlite3_complete'],
    'fix16':['fix16_mul','fix16_div'],
    'tlsf':['tlsf_create_with_pool','tlsf_malloc','tlsf_free','tlsf_realloc',
            'tlsf_block_size','tlsf_get_pool','tlsf_check','tlsf_check_pool'],
    'fastlz':['fastlz_compress_level','fastlz_decompress'],
    'optparse':['optparse_init','optparse_long','optparse_arg'],
    'rectpack':['stbrp_init_target','stbrp_pack_rects'],
}
shared.KERNELS=KERNELS

def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',nargs='?',type=Path)
    ap.add_argument('--out',type=Path,help='Write regenerated site and audit tables to scratch')
    args=ap.parse_args()
    if args.out and not args.root:
        ap.error('--out requires the scratch directory')
    digests=(HERE/'evidence.sha256').read_text().splitlines()
    assert len(digests)==22
    for line in digests:
        expected,path=line.split('  ')
        assert Path(path).name==path and audit.sha(HERE/path)==expected,path
    manifest,attempts,replay=[audit.table(HERE/(k+'.csv')) for k in ('manifest','attempts','unicorn')]
    elves=audit.table(HERE/'elf.csv')
    assert list(elves)==list(manifest)
    original=[*rows(OLD/'manifest.csv'),*rows(HERE.parent/'inputs/manifest.csv')]
    assert len(original)==54 and set(manifest).isdisjoint(x['program'] for x in original)
    assert set(r['rom_sha256'] for r in manifest.values()).isdisjoint(x['rom_sha256'] for x in original)
    assert list(manifest)==list(attempts)==list(replay)==list(vectors.SIZES)==list(KERNELS)
    sources=rows(HERE/'sources.csv')
    assert len(sources)==19 and set(r['program'] for r in sources)==set(manifest)
    for r in sources:
        assert len(bytes.fromhex(r['revision']))==20 and len(bytes.fromhex(r['sha256']))==32
        if args.root:
            assert audit.sha(args.root/'src'/r['program']/Path(r['path']).name)==r['sha256']
    if args.root:
        for file in ('manifest.csv','attempts.csv','unicorn.csv'):
            assert (HERE/file).read_bytes()==(args.root/'batch'/file).read_bytes()
    audit_rows,site_rows=[],[]
    for p,m in manifest.items():
        a,u=attempts[p],replay[p]
        assert m['group']=='finalapps' and a['status']=='pass' and a['divisor']=='1'
        assert (a['fault_symbol'],a['clean_a0'],a['fault_a0'])==('answer','600d0001','00000000')
        assert a['instructions']==m['instructions'] and 500000<=int(m['instructions'])<=2000000
        n,b,k=map(int,(a['instructions'],a['single'],a['repetitions']))
        assert 1<=k<=128 and (n==b if k==1 else b<500000 and (n-b)%(k-1)==0 and n-(n-b)//(k-1)<500000)
        assert m['traps']==m['never_written_bytes_read']=='0' and u['misa_adjusted']=='1'
        assert 0<int(u['nonzero_rd'])<n and 0<int(u['taken'])<int(u['conditional'])
        for key in ('instructions','conditional','jal_before_goal','jalr_before_goal'):
            assert u[key]==m[key]
        assert sha256(vectors.generate(p,1).encode()).hexdigest()==a['fixture_sha256']
        if args.root:
            assert audit.sha(args.root/'work'/(p+'.elf'))==elves[p]['elf_sha256']
            r,fs=shared.generate(args.root,p,m,a,u)
            audit_rows.append(r)
            site_rows.extend(fs)
    if args.root:
        for name,content in [('audit.csv',audit_rows),('sites.csv',site_rows)]:
            blob=shared.serialize(content)
            if args.out:
                args.out.mkdir(parents=True,exist_ok=True)
                (args.out/name).write_bytes(blob)
            else:
                assert (HERE/name).read_bytes()==blob
    d=args.out or HERE
    audits=audit.table(d/'audit.csv')
    sites=rows(d/'sites.csv')
    assert list(audits)==list(manifest)
    assert list(dict.fromkeys(r['program'] for r in sites))==list(manifest)
    for p,m in manifest.items():
        a,au=attempts[p],audits[p]
        assert 0<int(au['kernel'])<=int(a['body'])<=int(m['instructions'])
        assert 0<int(au['kernel_cond'])<=int(a['body_cond'])<=int(m['conditional'])
        assert int(au['max_stack'])+int(a['ram_static'])<=131072 and int(a['rom_used'])<=65536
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
