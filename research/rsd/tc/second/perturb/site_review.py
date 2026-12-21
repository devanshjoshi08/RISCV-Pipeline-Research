"""Post hoc attribution of archived COBS direction errors. No simulator or scoring runs."""
from collections import Counter
from pathlib import Path
import csv
import tarfile

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE=Path(__file__).resolve().parent


def read(file):
    with (HERE/file).open() as f:
        return list(csv.DictReader(f))


def pairs(file):
    rows=read(file)
    d={(r['program'],r['mode']):r for r in rows}
    assert len(d)==len(rows)==52
    return d


def archived_errors():
    refs={(r['program'],int(r['pc'])):(int(r['count']),int(r['taken'])) for r in read('sites.csv')}
    assert len(refs)==41*13
    total=pairs('data_results.csv')
    by_pc={}
    for archive in ['grid.tar.xz','guard.tar.xz']:
        with tarfile.open(HERE/archive,'r:xz') as source:
            for f in source:
                assert f.isfile() and f.name.endswith('.log')
                name,mode=f.name[:-4].rsplit('_',1)
                assert (name,mode) not in by_pc
                sites=by_pc[name,mode]={}
                for row in source.extractfile(f).read().decode().splitlines():
                    if not row.startswith('SITE '):
                        continue
                    pc,count,taken,miss,target=map(int,row.split()[1:])
                    assert (count,taken)==refs[name,pc] and 0<=miss<=count and target==0
                    assert pc not in sites
                    sites[pc]=miss
                assert len(sites)==41 and sum(sites.values())==int(total[name,mode]['errors'])
                assert refs[name,0x18dc][1]==30
    assert set(by_pc)==set(total)
    return by_pc,total


def main():
    by_pc,total=archived_errors()
    print('base candidate group byte_test limit_test copy_loop other net')
    for b,c in [('raw','joint'),('both','bothJ')]:
        for group in ['control','perm','redistribute','text']:
            totals=Counter()
            for (p,mode),r in total.items():
                if mode!=b or r['group']!=group:
                    continue
                delta={pc:n-by_pc[p,b][pc] for pc,n in by_pc[p,c].items()}
                assert sum(delta.values())==int(total[p,c]['errors'])-int(r['errors'])
                if group=='text':
                    assert all(delta[k]>0 for k in [0x188c,0x18dc,0x19f8])
                totals.update(delta)
            selected=[totals[k] for k in [0x188c,0x18dc,0x19f8]]
            net=sum(totals.values())
            print(b,c,group,*selected,net-sum(selected),net)


if __name__=='__main__':
    main()
