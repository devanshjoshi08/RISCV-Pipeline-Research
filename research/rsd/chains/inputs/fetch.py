"""Acquire explicit byte ranges. The extraction script never touches the network."""
import argparse, csv, hashlib, re, shutil, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 'https://zenodo.org/records/15883615/files/'
SIZES = dict(int=28237176352, fp=9410597496, media=1284842208, compress=13380362876,
             infra=9433352116, web=16301813332)
CACHE = 25165824
EXTEND = 48000000


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def get(w, g, start, end, cache=None, media=None):
    """Use half-open offsets and require a correct Content-Range."""
    assert 0 <= start < end <= SIZES[g]
    d = w/('tails' if end == SIZES[g] else 'ranges')
    d.mkdir(exist_ok=True)
    path = d/f'{g}.{start}.{end}'
    if not path.exists():
        part = path.with_suffix(path.suffix+'.part')
        if start == 0 and end == CACHE and cache:
            shutil.copyfile(cache/(g+'.xz'), part)
        elif g == 'media' and start == CACHE and end == EXTEND and media:
            shutil.copyfile(media, part)
        else:
            headers = d/f'{path.name}.headers'
            try:
                print(g,start,end,flush=True)
                subprocess.run(['curl','-fsSL','--retry','2','--max-time','150','--max-filesize',str(end-start),
                                '--range',f'{start}-{end-1}', '-D',headers,'-o',part,
                                BASE+g+'.tar.xz'], check=True)
                assert re.search(rf'(?im)^content-range:\s*bytes {start}-{end-1}/{SIZES[g]}\s*$',
                                 headers.read_text()), path
            finally:
                headers.unlink(missing_ok=True)
        assert part.stat().st_size == end-start
        part.rename(path)
    assert path.stat().st_size == end-start
    return path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path)
    p.add_argument('--cache',type=Path)
    p.add_argument('--media',type=Path)
    a=p.parse_args()
    a.work.mkdir(parents=True,exist_ok=True)
    with (HERE/'ranges.csv').open() as f:
        for r in csv.DictReader(f):
            path=get(a.work,r['group'],int(r['start']),int(r['end']),a.cache,a.media)
            assert sha(path)==r['sha256'], path


if __name__=='__main__':
    main()
