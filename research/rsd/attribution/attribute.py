"""Pair E24 retired conditional events by ordinal, checking PC and outcome."""
from pathlib import Path
import argparse
import collections
import csv
import gzip
import hashlib
import io
import re
import tarfile

if not __debug__:
    raise SystemExit("Checks require ordinary Python execution")
HERE = Path(__file__).resolve().parent
E24 = HERE.parent/'e24'
GROUPS = ('rtlorig', 'rtlunseen', 'rtlinputB')
SITE = re.compile(rb'^SITE (\d+) (\d+) ([01]) ([01])$', re.M)
SUFFIX, LOW, MARKER = (1 << 22)-1, (1 << 29)-1, 1 << 29
METRICS = 'events wrong30 wrong31 corrected regressed net nt_corrected nt_regressed'.split()
DIMENSIONS = 'group program pc state pattern history_diff decoded29_diff'.split()

def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def output(path, cols, rows):
    with path.open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(cols)
        w.writerows(rows)

def archive(path):
    """Stream files without extracting. Pair members within each image."""
    pairs = {}
    with tarfile.open(path, 'r|xz') as tar:
        for member in tar:
            m = re.fullmatch(r'(rtl\w+)/(.+)_ct(30|31)/(sim.log|code.sha256)', member.name)
            if not m:
                continue
            g, name, mode, kind = m.groups()
            files = pairs.setdefault((g, name), {})
            assert (mode, kind) not in files
            files[mode, kind] = tar.extractfile(member).read()
            if len(files) == 4:
                assert files['30','code.sha256'] == files['31','code.sha256']
                yield ((g,name), files['30','code.sha256'].split()[0].decode(),
                       files['30','sim.log'], files['31','sim.log'])
                del pairs[g,name]
    assert not pairs

def history(h):
    # R fills all 30 positions by repeating the two newest bits.
    r = (h & 3) * 0x15555555
    if (h ^ r) & SUFFIX:
        return 'nonperiodic', 'other', h & LOW
    pat = 'uniform' if (h & 3) in (0, 3) else 'alternating'
    if (h ^ r) & MARKER:
        return '22-29', pat, h & LOW
    return ('157+' if h == r else '30-156'), pat, r & LOW

def branch(pc, hword):
    w = int(hword,16)
    assert w & 127 == 0x63, (hex(pc),hword)
    op = {0:'beq',1:'bne',4:'blt',5:'bge',6:'bltu',7:'bgeu'}[(w>>12)&7]
    imm = (((w>>31)&1)<<12) | (((w>>7)&1)<<11) | (((w>>25)&63)<<5) | (((w>>8)&15)<<1)
    if imm & 4096:
        imm -= 8192
    return op,hex(pc+imm)

def verify_live(root, pair, digest, a, b):
    g,p = pair
    for mode,log in [('30',a),('31',b)]:
        d = root/g/(p+'_ct'+mode)
        assert log == (d/'sim.log').read_bytes(), d
        image = (d/'code.hex').read_bytes()
        assert hashlib.sha256(image).hexdigest() == digest, d
    return b''.join(bytes.fromhex(s.decode())[::-1] for s in image.splitlines())

def reduce_counts(detail, fields):
    keep = [DIMENSIONS.index(f) for f in fields]
    result = collections.defaultdict(lambda:[0]*len(METRICS))
    for key,values in detail.items():
        acc = result[tuple(key[i] for i in keep)]
        for j,v in enumerate(values):
            acc[j] += v
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,default=E24/'records.tar.xz')
    parser.add_argument('--live',type=Path,help='Verify live logs and extract branch words from both matching code.hex images')
    parser.add_argument('--out',type=Path,default=HERE)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    summary = {(g,r['program'],r['mode']):r for g in GROUPS for r in read(E24/(g+'.csv'))}
    sites = {(r['group'],r['program'],int(r['pc'],16),r['mode']):r for r in read(E24/'sites.csv')}
    words = {} if args.live else {
        (r['group'],r['program'],int(r['pc'],16)):r['word']
        for r in read(HERE/'opcodes.csv')
    }
    detail = collections.defaultdict(lambda:[0]*len(METRICS))
    active = collections.defaultdict(lambda:[0]*3)
    changed = []
    todo = set((g,p) for g,p,m in summary)
    for (g,p),digest,a,b in archive(args.archive):
        todo.remove((g,p))
        image = verify_live(args.live,(g,p),digest,a,b) if args.live else None
        for mode,log in [('30',a),('31',b)]:
            s = summary[g,p,mode]
            assert digest == s['sha256']
            assert b'Simulation result: pc_goal' in log
            assert b'prediction mismatch' not in log and b'Assertion failed' not in log
            assert log.count(b'\nSITE ') == int(s['conditional'])
        pairs = zip(SITE.finditer(a),SITE.finditer(b),strict=True)
        for idx,(x,y) in enumerate(pairs,1):
            pc,h0,p0,t = map(int,x.groups())
            pc1,h1,p1,t1 = map(int,y.groups())
            assert (pc,t) == (pc1,t1), (g,p,idx,pc,t,pc1,t1)
            assert 0 <= h0 < 2**30 and 0 <= h1 < 2**30
            loc = (g,p,pc)
            if loc not in words:
                assert image is not None
                words[loc] = '0x'+image[pc:pc+4][::-1].hex()
            state,pat,decoded = history(h1)
            key = (*loc,state,pat,int(h0!=h1),int((h0 & LOW)!=decoded))
            v = detail[key]
            v[0] += 1
            v[1] += p0 != t
            v[2] += p1 != t
            if state=='30-156':
                template = (h1 & 3)*0x15555555
                length = 157 - ((h1 ^ template) >> 22)
                assert 30 <= length <= 156
                arm = active[(*loc,pat,length,int(h0==template),t)]
                arm[0] += 1
                if p0 != p1:
                    arm[1 if p1==t else 2] += 1
            if p0 != p1:
                fixed = (p1==t)
                v[3 if fixed else 4] += 1
                v[5] += 1 if fixed else -1
                if t==0:
                    v[6 if fixed else 7] += 1
                changed.append((g,p,idx,hex(pc),t,p0,p1,hex(h0),hex(h1),*key[3:]))
        assert idx == int(summary[g,p,'30']['conditional']) == int(summary[g,p,'31']['conditional'])
    assert not todo
    assert all(v[1]-v[2] == v[5] == v[3]-v[4] for v in detail.values())
    pcdata = reduce_counts(detail,DIMENSIONS[:3])
    assert len(pcdata)*2 == len(sites) and pcdata.keys() == words.keys()
    annotation = {}
    for loc,v in pcdata.items():
        a,b = (sites[loc+(m,)] for m in ('30','31'))
        assert v[0] == int(a['count']) == int(b['count'])
        assert v[1:3] == [int(a['misses']),int(b['misses'])]
        assert a['symbol']==b['symbol']
        annotation[loc] = (a['symbol'], *branch(loc[2], words[loc]))
    output(args.out/'active.csv',
           'group program pc symbol pattern length full_template_match actual events corrected regressed'.split(),
           ((*k[:2],hex(k[2]),annotation[k[:3]][0],*k[3:],*v) for k,v in sorted(active.items()) if v[1] or v[2]))
    assert sum(v[1]+v[2] for v in active.values()) == sum(v[3]+v[4] for k,v in detail.items() if k[3]=='30-156')
    if args.live:
        output(args.out/'opcodes.csv','group program pc word'.split(),
               ((g,p,hex(pc),w) for (g,p,pc),w in sorted(words.items())))
    for (g,p),v in reduce_counts(detail,DIMENSIONS[:2]).items():
        a,b = (summary[g,p,m] for m in ('30','31'))
        assert v[1:3] == [int(a['direction_miss']),int(b['direction_miss'])]
    for stem,fields in [('programs',DIMENSIONS[:2]), ('sites',DIMENSIONS[:3]),
                        ('states',DIMENSIONS[:1]+DIMENSIONS[3:5]),
                        ('groups',DIMENSIONS[:1]+DIMENSIONS[3:]), ('detail',DIMENSIONS)]:
        by_pc = 'pc' in fields
        rows = []
        for k,v in sorted(reduce_counts(detail,fields).items()):
            if by_pc:
                k = (*k[:2],hex(k[2]),*annotation[k[:3]],*k[3:])
            rows.append((*k,*v))
        if by_pc:
            fields = fields[:3]+['symbol','op','target']+fields[3:]
        output(args.out/(stem+'.csv'),fields+METRICS,rows)
    with (args.out/'disagreements.csv.gz').open('wb') as f:
        with gzip.GzipFile(fileobj=f,filename='',mode='wb',mtime=0) as z:
            with io.TextIOWrapper(z,encoding='utf-8',newline='') as text:
                w = csv.writer(text,lineterminator='\n')
                w.writerow('group program index pc actual pred30 pred31 h30 h31'.split()+DIMENSIONS[3:])
                w.writerows(sorted(changed))
    print('Paired',len(summary)//2,'images,',len(pcdata),'sites and',sum(v[0] for v in pcdata.values()),'retired branch events')
    print('group',*METRICS)
    for k,v in sorted(reduce_counts(detail,['group']).items()):
        print(*k,*v)

if __name__=='__main__':
    main()
