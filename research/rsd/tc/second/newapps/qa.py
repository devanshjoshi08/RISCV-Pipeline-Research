"""Independent functional replay checks and instruction accounting, no RTL."""
import argparse
import csv
from hashlib import sha256
import io
from pathlib import Path
import struct
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'unseen'))
import audit
import data

KERNELS = {
    'inih': ['ini_parse_string'],
    'nanoprintf': ['npf_snprintf_'],
    # All UTF-8 library functions inline. This counts the whole inner driver.
    'utf8': ['benchmark'],
    'heatshrink': ['heatshrink_decoder_'+f for f in ('reset','sink','poll','finish')],
    'cobs': ['cobs_encode','cobs_decode'],
    'minmea': ['minmea_sentence_id','minmea_parse_rmc'],
    'cmp': ['cmp_init','cmp_read_array','cmp_read_map','cmp_read_str','cmp_read_int'],
    'fft': ['fft_main'],
    'iir': ['iir_main'],
}

BASE = 0x80000000
LIMIT = BASE + 131072
MASK = 0xffffffff


def sign(v, n):
    x = 1 << (n-1)
    return (v ^ x)-x


def generate(root, name, m, a, u):
    batch, work = root/'batch', root/'work'
    sym = {k:int(v,16) for k,v in audit.symbols(work/(name+'.elf')).items()}
    static = audit.check_elf(work,name)
    assert static - BASE == int(a['ram_static'])
    for ext in ('hex','rom','regs','trace'):
        path = batch/(name+'.'+ext)
        assert audit.sha(path) == m[ext+'_sha256'] == audit.sha(work/path.name)
    trace = (batch/(name+'.trace')).read_bytes()
    rom = (batch/(name+'.rom')).read_bytes()
    assert len(rom)==65536 and len(trace)==24*int(m['instructions'])
    ram = bytearray([0xa5]) * (LIMIT-BASE)
    written = bytearray(len(ram))
    x = [0]*32
    entries = {sym[f]:f for f in KERNELS[name]}
    calls = dict.fromkeys(KERNELS[name],0)
    resume = end_kernel = None
    body = kernel = bc = kc = loads = stores = cond = taken = 0
    sites, body_sites = {},set()
    low, expected = LIMIT, 0x1000
    for pc,w,nxt,rd,v,flags in struct.iter_unpack('<6I',trace):
        assert pc == expected and not pc%4 and 0x1000 <= pc < len(rom)
        assert struct.unpack_from('<I',rom,pc)[0] == w
        expected = nxt
        if pc == end_kernel:
            end_kernel = None
        if pc == resume:
            assert end_kernel is None
            resume = None
        if pc == sym['benchmark_body']:
            assert resume is None
            resume = x[1]
        if pc in entries and not end_kernel:
            assert resume
            end_kernel = x[1]
            calls[entries[pc]] += 1
        if resume:
            body += 1
            bc += flags&1
            if flags&1:
                body_sites.add(pc)
        if end_kernel:
            kernel += 1
            kc += flags&1
        op = w&127
        rs1,rs2,f = (w>>15)&31,(w>>20)&31,(w>>12)&7
        if op in (0x03,0x23):
            store = op==0x23
            size = 1<<(f&3)
            assert f in ((0,1,2) if store else (0,1,2,4,5))
            imm = (w>>20) if not store else ((w>>25)<<5)|((w>>7)&31)
            addr = (x[rs1]+sign(imm,12)) & MASK
            assert addr % size == 0
            if addr < len(rom):
                assert not store and addr+size <= len(rom)
                part = rom[addr:addr+size]
            else:
                assert BASE <= addr <= LIMIT-size
                assert addr+size <= static or (x[2] and addr >= x[2])
                where = slice(addr-BASE,addr-BASE+size)
                if store:
                    stores += 1
                    written[where] = bytes([1])*size
                    ram[where] = x[rs2].to_bytes(4,'little')[:size]
                else:
                    assert all(written[where])
                    part = ram[where]
            if not store:
                loads += 1
                val = int.from_bytes(part,'little',signed=f<4)&MASK
                assert not rd or v==val
        if op==0x63:
            delta = ((w>>7)&30) | ((w>>20)&2016) | ((w&128)<<4) | ((w>>31)<<12)
            target = pc + sign(delta,13)
            assert target != pc+4 and flags in (1,3)
            yes = flags>>1
            assert nxt == (target if yes else pc+4)
            sr = sites.setdefault(pc,dict(program=name,pc=pc,word=f'{w:08x}',target=target,
                                           count=0,taken=0))
            sr['count'] += 1
            sr['taken'] += yes
            cond += 1
            taken += yes
        if rd:
            x[rd] = v
        if x[2]:
            low = min(low,x[2])
    assert pc == expected == 0x1004 and w==0x6f and x[10]==0x600d0001
    assert [int(r,16) for r in (batch/(name+'.regs')).read_text().split()]==x
    assert low >= static and not resume and not end_kernel
    assert all(calls.values()) and 0 < kernel <= body and 0 < kc <= bc
    assert (body,bc,len(body_sites))==tuple(int(a[k]) for k in ('body','body_cond','body_sites'))
    assert cond==int(m['conditional']) and taken==int(u['taken'])
    row = dict(program=name,loads=loads,stores=stores,max_stack=LIMIT-low,
               kernel=kernel,kernel_cond=kc,kernel_calls=sum(calls.values()),sites=len(sites))
    return row,[sites[k] for k in sorted(sites)]


def serialize(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',nargs='?',type=Path)
    ap.add_argument('--out',type=Path,help='Save regenerated audit and site tables in scratch')
    args = ap.parse_args()
    if args.out and not args.root:
        ap.error('--out requires regenerated inputs')
    manifest, attempts, replay = [audit.table(HERE/(k+'.csv')) for k in ['manifest','attempts','unicorn']]
    assert list(manifest)==list(replay)==list(KERNELS)
    assert list(attempts)==[*manifest,'filterbank'] and attempts['filterbank']['status']=='over_2M'
    assert set(attempts).isdisjoint(audit.table(HERE.parent/'inputs'/'manifest.csv'))
    assert {r['program'] for r in csv.DictReader((HERE/'sources.csv').read_text().splitlines())}==set(attempts)
    if args.root:
        for k in ['manifest.csv','attempts.csv','unicorn.csv']:
            assert (HERE/k).read_bytes()==(args.root/'batch'/k).read_bytes()
    audits,sites = [],[]
    for name,m in manifest.items():
        a,u = attempts[name],replay[name]
        assert a['status']=='pass' and a['clean_a0']=='600d0001' and a['fault_a0']=='00000000'
        assert a['instructions']==m['instructions'] and 200000 <= int(a['instructions']) <= 2000000
        assert m['traps']==m['never_written_bytes_read']=='0' and u['misa_adjusted']=='1'
        for k in ['instructions','conditional','jal_before_goal','jalr_before_goal']:
            assert u[k]==m[k]
        if name in data.SIZES:
            assert sha256(data.generate(name,int(a['divisor'])).encode()).hexdigest()==a['fixture_sha256']
        if args.root:
            row,fs = generate(args.root,name,m,a,u)
            audits.append(row)
            sites.extend(fs)
    if args.root:
        for k,rows in [('audit.csv',audits),('sites.csv',sites)]:
            encoded = serialize(rows)
            if args.out:
                args.out.mkdir(parents=True,exist_ok=True)
                (args.out/k).write_bytes(encoded)
            else:
                assert (HERE/k).read_bytes()==encoded
    d = args.out or HERE
    audits = audit.table(d/'audit.csv')
    sites = list(csv.DictReader((d/'sites.csv').read_text().splitlines()))
    assert list(audits)==list(manifest)
    for name,m in manifest.items():
        a,au = attempts[name],audits[name]
        assert 0 < int(au['kernel']) <= int(a['body']) <= int(m['instructions'])
        assert 0 < int(au['kernel_cond']) <= int(a['body_cond']) <= int(m['conditional'])
        assert int(au['max_stack'])+int(a['ram_static'])<=131072 and int(a['rom_used'])<=65536
        fs = [r for r in sites if r['program']==name]
        assert len(fs)==len(set(r['pc'] for r in fs))==int(au['sites'])
        assert sum(int(r['count']) for r in fs)==int(m['conditional'])
        assert sum(int(r['taken']) for r in fs)==int(replay[name]['taken'])
    print('Verified',len(manifest),'programs,',sum(int(r['instructions']) for r in manifest.values()),
          'instructions,',sum(int(r['conditional']) for r in manifest.values()),'conditionals,',
          len(sites),'static program/PC pairs')


if __name__=='__main__':
    main()
