"""Check fixed executable, data invariants, and per-PC execution counts offline or on images."""
import argparse
import csv
from hashlib import sha256
import io
from pathlib import Path
import struct
from generate import HERE,NEW,table,digest,symbols,bytes_only,variants,encode,EXPECTED,SOURCE,TEXT,check_elf

def render(rows):
    stream=io.StringIO()
    w=csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue().encode()


def decode(packet):
    output=bytearray()
    i=empty=full=0
    while i<len(packet):
        length=packet[i]
        assert length and i+length<=len(packet)
        empty+=length==1
        full+=length==255
        output.extend(packet[i+1:i+length])
        i+=length
        if i<len(packet) and length!=255:
            output.append(0)
    assert full==10
    return bytes(output),empty


def profile(path,rom,name):
    sites={}
    stream=sha256()
    pc_expected=0x1000
    for pc,w,nxt,rd,v,flags in struct.iter_unpack('<6I',path.read_bytes()):
        assert pc==pc_expected and TEXT.start<=pc<TEXT.stop and pc%4==0
        assert struct.unpack_from('<I',rom,pc)[0]==w
        pc_expected=nxt
        if flags&1:
            assert flags in (1,3) and w&127==0x63 and not rd and not v
            stream.update(struct.pack('<IB',pc,flags>>1))
            delta=((w>>7)&30) | ((w>>20)&2016) | ((w&128)<<4) | ((w>>31)<<12)
            target=pc+delta-(8192 if delta>=4096 else 0)
            assert target!=pc+4 and nxt==(target if flags==3 else pc+4)
            sr=sites.setdefault(pc,dict(program=name,pc=pc,word=f'{w:08x}',target=target,count=0,taken=0))
            sr['count']+=1
            sr['taken']+=flags>>1
    assert pc==pc_expected==0x1004 and w==0x6f
    return [sites[pc] for pc in sorted(sites)],stream.hexdigest()


def signature(rows):
    return sha256(''.join(f"{r['pc']} {r['word']} {r['target']} {r['count']} {r['taken']}\n"
                          for r in rows).encode()).hexdigest()


def generate(new,root,manifest,checks):
    original=(new/'work/cobs.rom').read_bytes()
    elf=(new/'work/cobs.elf').read_bytes()
    expect=symbols(new/'work/cobs.elf')
    assert sha256(original).hexdigest()==table(NEW/'manifest.csv')['cobs']['rom_sha256']
    profiles,sites=[],[]
    batch,work=root/'batch',root/'work'
    for f in ['checks.csv','manifest.csv','unicorn.csv']:
        assert (batch/f).read_bytes()==(HERE/f).read_bytes()
    items=list(variants(new/'src',original[SOURCE]))
    assert len(items)==len(manifest)==13
    for name,(group,seed,fixture,source) in zip(manifest,items):
        m,c=manifest[name],checks[name]
        assert (group,seed,fixture)==(c['category'],int(c['seed']),c['fixture'])
        out_elf=work/(name+'.elf')
        check_elf(work,name)
        assert symbols(out_elf)==expect and digest(out_elf)==c['elf_sha256']
        for ext in ['hex','rom','trace','regs']:
            assert digest(batch/(name+'.'+ext))==m[ext+'_sha256']
        rom=(batch/(name+'.rom')).read_bytes()
        assert rom==(work/(name+'.rom')).read_bytes()
        assert rom==bytes_only(original,source,encode(source))
        assert out_elf.read_bytes()==bytes_only(elf,source,encode(source))
        assert sha256(rom[TEXT]).hexdigest()==c['text_sha256']
        assert sha256(rom[SOURCE]).hexdigest()==c['source_sha256']
        assert sha256(rom[EXPECTED]).hexdigest()==c['expected_sha256']
        assert int(c['changed_bytes'])==sum(a!=b for a,b in zip(original,rom))
        decoded,empty=decode(rom[EXPECTED])
        assert decoded==source
        lengths=list(map(len,source.split(b'\0')))
        assert empty==sum(x%254==0 for x in lengths)
        assert int(c['chunks'])==sum(x//254 for x in lengths)
        assert int(c['zero_count'])==len(lengths)-1
        assert int(c['long_runs'])==sum(x>=254 for x in lengths)
        assert int(c['last_run'])==lengths[-1] and int(c['maxrun'])==max(lengths)
        trace=batch/(name+'.trace')
        assert trace.stat().st_size==24*int(m['instructions'])
        rows,stream=profile(trace,rom,name)
        sites.extend(rows)
        profiles.append(dict(program=name,empty_blocks=empty,zero_length_runs=lengths.count(0),
                             pc_counts_sha256=signature(rows),ordered_pc_direction_sha256=stream))
    return profiles,sites


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('newapps',nargs='?',type=Path)
    p.add_argument('root',nargs='?',type=Path)
    p.add_argument('--save',type=Path,help='save regenerated profiles in scratch')
    a=p.parse_args()
    if bool(a.root)!=bool(a.newapps) or (a.save and not a.root):
        p.error('supply both newapps and perturb roots to verify images')
    m,c,u=[table(HERE/f) for f in ['manifest.csv','checks.csv','unicorn.csv']]
    assert list(m)==list(c)==list(u)==['cobs_control']+[f'cobs_{g}{i}' for g in
             ['perm','redistribute','text'] for i in range(1,5)]
    original=table(NEW/'manifest.csv')['cobs']
    for k in set(original)-{'program','group'}:
        assert original[k]==m['cobs_control'][k]
    assert len({r['text_sha256'] for r in c.values()})==1
    for key,data in [('source_sha256',c),('expected_sha256',c),('rom_sha256',m),('trace_sha256',m)]:
        assert len({r[key] for r in data.values()})==13
    if a.root:
        profiles,sites=generate(a.newapps,a.root,m,c)
        for f,content in [('structure.csv',profiles),('sites.csv',sites)]:
            if a.save:
                a.save.mkdir(parents=True,exist_ok=True)
                (a.save/f).write_bytes(render(content))
            else:
                assert (HERE/f).read_bytes()==render(content)
    d=a.save or HERE
    structs=table(d/'structure.csv')
    assert list(structs)==list(c)
    assert len({r['ordered_pc_direction_sha256'] for r in structs.values()})==13
    with (d/'sites.csv').open() as f:
        sites=list(csv.DictReader(f))
    with (NEW/'sites.csv').open() as f:
        base=[r for r in csv.DictReader(f) if r['program']=='cobs']
    for name,r in m.items():
        v,j,k=c[name],u[name],structs[name]
        assert v['chunks']=='10' and v['clean_a0']=='600d0001' and v['fault_a0']=='00000000'
        assert int(v['changed_bytes'])<=10251
        assert r['never_written_bytes_read']==r['traps']=='0' and j['misa_adjusted']=='1'
        for col in ['instructions','conditional','jal_before_goal','jalr_before_goal']:
            assert r[col]==j[col]
        rows=[s for s in sites if s['program']==name]
        assert len(rows)==len(set(s['pc'] for s in rows))==41
        assert signature(rows)==k['pc_counts_sha256']
        assert sum(int(s['count']) for s in rows)==int(r['conditional'])
        assert sum(int(s['taken']) for s in rows)==int(j['taken'])
        if v['category']=='text':
            assert v['long_runs']=='10'
            continue
        assert v['zero_count']=='438' and v['last_run']=='2'
        assert [s['pc'] for s in rows]==[s['pc'] for s in base]
        if v['category'] in ('perm','control'):
            assert signature(rows)==signature(base)
        else:
            delta=(int(k['empty_blocks'])-int(structs['cobs_control']['empty_blocks']))*3
            assert delta>0 and int(r['instructions'])==int(original['instructions'])-10*delta
            assert int(r['conditional'])==int(original['conditional'])-delta
            diffs={int(x['pc']):(int(x['count'])-int(y['count']),int(x['taken'])-int(y['taken']))
                   for x,y in zip(rows,base) if (x['count'],x['taken'])!=(y['count'],y['taken'])}
            assert diffs=={0x19c8:(0,delta),0x19f8:(0,delta),0x1a0c:(-delta,0),
                           0x1a10:(-delta,0),0x1a44:(delta,delta)}
    print('PASS',len(m),'images, one instruction stream layout,',sum(int(r['instructions']) for r in m.values()),
          'retirements,',sum(int(r['conditional']) for r in m.values()),'conditionals')


if __name__=='__main__':
    main()
