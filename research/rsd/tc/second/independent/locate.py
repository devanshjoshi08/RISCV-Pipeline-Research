"""Resolve retired sites to ELF text symbols and dynamic kernel calls on rebuilt fixtures."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import struct
from subprocess import check_output
import sys
from check import PROGRAMS, table, per_program, verify_refs

# Match the workload team's named kernel boundaries. The UTF-8 driver includes inlined work.
KERNEL = {
    'inih': ('ini_parse_string',), 'nanoprintf': ('npf_snprintf_',), 'utf8': ('benchmark',),
    'heatshrink': tuple('heatshrink_decoder_'+f for f in ('reset','sink','poll','finish')),
    'cobs': ('cobs_encode','cobs_decode'), 'minmea': ('minmea_sentence_id','minmea_parse_rmc'),
    'cmp': ('cmp_init','cmp_read_array','cmp_read_map','cmp_read_str','cmp_read_int'),
    'fft': ('fft_main',), 'iir': ('iir_main',)
}


def symbols(root,p):
    lines = check_output(['riscv64-elf-nm','-Sn',root/'work'/(p+'.elf')],text=True)
    entries={}
    for line in lines.splitlines():
        tokens = line.split()
        if len(tokens)==4:
            start,size,typ,name = tokens
            entries[name]=(int(start,16),int(size,16),typ)
    return entries


def inputs(root, p, metadata):
    for ext in ('trace','rom'):
        data=(root/'batch'/(p+'.'+ext)).read_bytes()
        assert sha256(data).hexdigest()==metadata[ext+'_sha256']
        if ext=='trace':
            trace=data
    assert len(data)==65536 and len(trace)==24*int(metadata['instructions'])
    return trace,data


def source_check(root):
    for r in table('sources'):
        if r['program'] in ('fft','iir','cobs') and r['path'].endswith('.c'):
            code=(root/'src'/r['program']/Path(r['path']).name).read_bytes()
            assert sha256(code).hexdigest()==r['sha256']


def count(root,p,refs,metadata,expected):
    trace,rom=inputs(root,p,metadata)
    syms=symbols(root,p)
    entrypoints={syms[k][0]:'kernel' for k in KERNEL[p]}
    if p in ('fft','iir'):
        entrypoints[syms[p+'_init'][0]]='initialization'
    counts={pc:Counter() for pc in refs}
    active='other'
    resume=None
    ra=kernel=0
    for pc,w,nxt,rd,val,flag in struct.iter_unpack('<6I',trace):
        if pc==resume:
            active='other'
            resume=None
        if pc in entrypoints and not resume:
            assert ra
            resume=ra
            active=entrypoints[pc]
        if rd==1:
            ra=val
        kernel+=active=='kernel'
        if flag&1:
            assert struct.unpack_from('<I',rom,pc)[0]==w==refs[pc][3]
            counts[pc][active]+=1
    assert resume is None and kernel==int(expected['kernel'])
    assert sum(r['kernel'] for r in counts.values())==int(expected['kernel_cond'])
    for pc,c in sorted(counts.items()):
        n,t,target,w=refs[pc]
        assert sum(c.values())==n
        functions=sorted((k,v) for k,v in syms.items() if v[2] in 'TtWw' and v[0]<=pc<v[0]+v[1])
        names='|'.join(k for k,v in functions)
        if p=='cobs' and pc in (6284,6360,6364):
            assert names=='cobs_encode'
        yield dict(program=p,pc=pc,function=names,count=n,taken=t,word=f'{w:08x}',target=target,
                   kernel=c['kernel'],initialization=c['initialization'],other=c['other'],
                   category=next(iter(c)) if len(c)==1 else 'mixed')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path,help='Rebuilt newapps scratch containing batch, src and work')
    root=ap.parse_args().root
    source_check(root)
    refs,meta=verify_refs()
    audit=per_program('audit')
    results=[r for p in PROGRAMS for r in count(root,p,refs[p],meta[p],audit[p])]
    out=csv.DictWriter(sys.stdout,list(results[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(results)
