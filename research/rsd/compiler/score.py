"""Check image identities and compare predictor cycle counts within each GCC build."""
import csv
from hashlib import sha256
from math import exp, log
from pathlib import Path
from statistics import mean, median
import sys

HERE=Path(__file__).resolve().parent
ORIG=HERE.parent/'unseen'


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def indexed(path):
    data = rows(path)
    out = {r['program']:r for r in data}
    assert len(out)==len(data)==8, path
    return out


def write(path,data):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)


def ratios(r):
    return 100*(exp(mean(map(log,r)))-1)


def score(work):
    summaries=[];pairs=[]
    original = indexed(ORIG/'manifest.csv')
    for build,folder,results in [('O2',ORIG,HERE.parent/'e23/unseen23.csv'),
                                 ('Os',work/'batch',work/'runs/summary.csv')]:
        manifest=indexed(folder/'manifest.csv')
        refs=indexed(folder/'reference.csv')
        stats=indexed(folder/'branches.csv')
        attempts=indexed(folder/'attempts.csv')
        assert all(list(d)==list(original) for d in [manifest,refs,stats,attempts])
        all_runs=[r for r in rows(results) if r['mode'] in ('30','31')]
        runs={(r['program'],r['mode']):r for r in all_runs}
        assert len(all_runs)==len(runs)==16
        by_program={};deltas=[]
        for p,m in manifest.items():
            b=stats[p];ref=refs[p];o=original[p]
            assert m['repetitions']==o['repetitions'] and attempts[p]['status']=='PASS'
            assert ref['a0']=='600d0001' and ref['corrupt_a0']=='00000000'
            assert ref['instructions']==b['instructions']==m['instructions']
            assert m['hex_sha256']==b['sha256']
            raw,phase=(runs[p,mode] for mode in ['30','31'])
            for r in (raw,phase):
                assert r['model']=='ct' and r['sweep']=='0'
                assert r['sha256']==b['sha256'] and r['instructions']==b['instructions']
                assert r['conditional']==b['conditional']
                assert int(r['jumps_before_goal'])==int(b['jal_before_goal'])+int(b['jalr_before_goal'])
                assert r['unmatched']==r['overflow']=='0'
                assert int(r['accepted'])==int(r['serviced'])+int(r['pending'])
                assert r['writes']==r['serviced']
                if build=='Os':
                    d=work/'runs'/(p+'_ct'+r['mode'])
                    image=(d/'code.hex').read_bytes()
                    assert image==(folder/(p+'.hex')).read_bytes()
                    assert sha256(image).hexdigest()==b['sha256']
                    expected=ref['x0_through_x31'].split()+['00001004']+['0']*32
                    assert [int(x,16) for x in (d/'reg.out.hex').read_text().split()]==[int(x,16) for x in expected]
            ratio=int(phase['cycles'])/int(raw['cycles'])
            by_program[p]=ratio
            dm=int(phase['direction_miss'])-int(raw['direction_miss'])
            mpki=1000*dm/int(b['instructions'])
            deltas.append(mpki)
            pairs.append(dict(program=p,build=build,repetitions=m['repetitions'],instructions=b['instructions'],
                sites=m['branch_sites'],conditional=b['conditional'],raw_cycles=raw['cycles'],
                phase_cycles=phase['cycles'],cycle_change_pct=round(100*(ratio-1),6),
                raw_direction_miss=raw['direction_miss'],phase_direction_miss=phase['direction_miss'],
                delta_direction_mpki=round(mpki,6),
                delta_memory_recovery=int(phase['memory_recoveries'])-int(raw['memory_recoveries']),
                delta_decode_flushes=int(phase['decode_flushes'])-int(raw['decode_flushes'])))
        changes=list(by_program.values())
        best=min(by_program,key=by_program.get)
        summaries.append(dict(build=build,programs=len(changes),cycle_change_pct=round(ratios(changes),6),
            median_change_pct=round(median(100*(c-1) for c in changes),6),
            wins=sum(v<1 for v in changes),ties=changes.count(1),losses=sum(v>1 for v in changes),
            best=best,omit_best_pct=round(ratios([v for p,v in by_program.items() if p!=best]),6),
            mean_delta_direction_mpki=round(mean(deltas),6)))
    write(work/'pairs.csv',pairs)
    write(work/'aggregate.csv',summaries)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    score(Path(sys.argv[1]))
