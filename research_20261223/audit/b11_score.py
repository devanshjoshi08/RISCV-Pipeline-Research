"""Score paired scheduler replays and check complete arms."""
from pathlib import Path
import csv,collections,sys,hashlib
from b11 import HERE,DOMAINS,MODES
def verify(rows):
    grouped=collections.defaultdict(dict)
    for r in rows:
        tr=r['trace']; key=(r.get('seed','native'),tr.split('_')[1],r['mode'])
        assert tr.endswith('_0') and tr not in grouped[key]
        vals={k:int(v)for k,v in r.items()if k not in ('trace','seed','stream_hash','input_sha256','mode')}
        assert vals['net']==vals['saved']-vals['lost']
        assert vals['recomputed']>=vals['verified']
        assert vals['candidates']>=vals['matches']>=vals['filtered']>=vals['changed_alloc']
        assert vals['filtered']==sum(vals[k]for k in ('penalty','weaken','replacement'))
        assert vals['filtered']==(0 if key[2]=='plain'else vals['matches']-(vals['notstrict']if key[2]=='strict'else 0))
        assert not vals['first_diff'] or vals['earliest']<vals['first_diff']
        if key[2]=='plain':
            assert not vals['saved']+vals['lost'] and not vals['cycles_saved']
        else:
            plain=grouped[key[:2]+('plain',)][tr]
            assert plain['errors']==vals['errors']+vals['net'] and plain['cycles']==vals['cycles']+vals['cycles_saved']
            assert plain['branches']==vals['branches']
        grouped[key][tr]=vals
    return grouped
def summarize(groups):
    def total(rows,k):return sum(x[k]for x in rows.values())
    print('seed member mode baseline errors net% saved lost cycles_saved wins branch_net_without_web net_by_trace dropped penalty weaken replacement samecycle younger_fail strict_fail age verified')
    for (seed,member,mode),rows in groups.items():
        names=[f'{name}_{member}_0'for name in DOMAINS]
        assert set(rows)==set(names)
        ctrl=groups[seed,member,'plain'];base=total(ctrl,'errors')
        vals=[rows[k]['net']for k in names]
        effect=total(rows,'net')
        print(seed,member,mode,base,effect,round(100*effect/base,3),*[total(rows,k)for k in ('saved','lost','cycles_saved')],sum(x>0 for x in vals),sum(vals[:-1]),','.join(map(str,vals)),*[total(rows,k)for k in ('filtered','penalty','weaken','replacement','samecycle','younger','notstrict','aged','verified')])
if __name__=='__main__':
    paths=sys.argv[1:]or ['b11_base.csv','b11_member1.csv','b11_keys.csv']
    groups=verify([row for x in paths for row in csv.DictReader(Path(x).open())])
    summarize(groups)
