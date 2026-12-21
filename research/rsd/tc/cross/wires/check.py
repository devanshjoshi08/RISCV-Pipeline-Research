"""Audit all three tag-only runs and extract separate addresses/tags from endpoint slack."""
import argparse,csv,io,json,lzma,sys,re
from pathlib import Path
from decimal import Decimal
from hashlib import sha256
here=Path(__file__).resolve().parent
layout=here.parent/'layout'
sys.path.insert(0,str(layout))
import audit
from sources import sources
if not __debug__: raise RuntimeError('Enable assertions')
SEEDS=(314,315,316)
MODES=('raw','window','tag')
CASES=[(s,m) for s in SEEDS for m in MODES]
NEW=[(s,'tag') for s in SEEDS]
FILES=['sources.py','prepare.sh','map.py','assemble.py','run.sh','proof.py','patchsat.py','../route/patch.py','../route/modes.json']
TAG='fc77f54319ad4189dd308f35ea1c47ea93b69926e227af215990ae7f7f4fc07e'

def hashes():
    return {f:sha256((here/f).read_bytes()).hexdigest() for f in FILES}

def collect(root):
    audit.FULL=set(NEW)
    audit.ALL=NEW
    audit.PINS={'tag':TAG}
    logs=audit.collect(root)
    logs['wires']=hashes()
    files=['ports.log','ports.sv','core_delta.sv','tag.sv']
    logs['delta']={f:(root/'mapped'/f).read_text() for f in files}
    return logs

def integrate(data):
    base=json.loads(lzma.decompress((layout/'reports.json.xz').read_bytes()))
    assert data['source']==base['source'] and data['wires']==hashes()
    assert 'ERROR:' not in data['maps']['map.log']
    assert data['delta']['ports.log'].count('SAT proof finished - no model found: SUCCESS!')==1
    for s,m in NEW:
        base[f'{s}_{m}']=data[f'{s}_{m}']
    for f in ('cost.csv','paths.csv'):
        front=(layout.parent.parent/'second/quantcost'/f).read_text()
        v=data['maps'][f]
        assert v.startswith(front) and base['maps'][f].startswith(front)
        base['maps'][f]+=v[len(front):]
    audit.FULL=set(CASES)
    result=audit.report(base,group=CASES)
    for f in ('summary.csv','geometry.csv','physical.csv','paired.csv','paths.csv'):
        native=[r for r in (layout/f).read_text().splitlines() if ',literal,' not in r]
        assert native==[r for r in result[f].splitlines() if ',tag,' not in r]
    return result,base

def budgets(log):
    body=log.split('ENDPOINTS max\n')[1].split('\n\n')[0]
    rows={}
    for line in body.splitlines()[2:]:
        x=line.split()
        hit=re.fullmatch(r'([RBW])(4|8|16|32|64)_(\d+)/D',x[2])
        if not hit: continue
        kind,bank,bit=hit[1],int(hit[2]),int(hit[3])
        endpoint={'R':'read_row','B':'requested_tag','W':'train_tag' if bit>=8 else 'train_row'}[kind]
        k=(endpoint,bank,bit)
        assert k not in rows
        rows[k]=(Decimal(1800)-1000*Decimal(x[-1]),x[0],x[2])
    assert len(rows)==170
    for endpoint in ('read_row','requested_tag','train_row','train_tag'):
        for bank in (4,8,16,32,64,'short','all'):
            a=[v for (e,b,j),v in rows.items() if e==endpoint and
               (bank=='all' or (bank=='short' and b<=16) or bank==b)]
            assert len(a)==(8 if 'row' in endpoint else 9)*({'all':5,'short':3}.get(bank,1))
            yield (endpoint,bank),max(a)

def tables(data):
    result,full=integrate(data)
    changes=[]
    for s in SEEDS:
        ref=sources(full[f'{s}_raw']['final.v'])
        for mode in ('tag','window'):
            active=sources(full[f'{s}_{mode}']['final.v'])
            assert len(active)==len(ref)==170 and ref.keys()==active.keys()
            diff={n for n in ref if ref[n]!=active[n]}
            expected={f'{k}_{bit}' for w in (4,8,16) for k,bit in [(f'B{w}',8),(f'W{w}',16)]}
            if mode=='window': expected.update({f'{p}{w}_7' for p in 'RW' for w in (4,8,16)})
            assert diff==expected
            for n in sorted(diff):
                assert ref[n]<active[n]
                added=active[n]-ref[n]
                changes.append(dict(seed=s,design=mode,destination=n,raw_sources=len(ref[n]),sources=len(active[n]),
                                    extra=len(added),extra_live=sum(v.startswith('H_') for v in added),
                                    extra_saved=sum(v.startswith('Saved_') for v in added)))
    result['fanin.csv']=audit.csvtext(changes)
    rows=[]
    for s in SEEDS:
        for corner in audit.CORNERS:
            groups={m:dict(budgets(full[f'{s}_{m}'][f'final_{corner}.log'])) for m in MODES}
            for endpoint,bank in groups['raw']:
                vals={m:d[endpoint,bank] for m,d in groups.items()}
                row=dict(seed=s,corner=corner,group=endpoint,bank=bank)
                for m,(v,start,end) in vals.items():
                    row[m+'_ps']=f'{v:.3f}'
                    if m!='raw':
                        row[m+'_vs_raw_ps']=f'{v-vals["raw"][0]:.3f}'
                row['tag_vs_window_ps']=f'{vals["tag"][0]-vals["window"][0]:.3f}'
                for m,(v,start,end) in vals.items():
                    row[m+'_start']=start
                    row[m+'_end']=end
                rows.append(row)
    result['addresses.csv']=audit.csvtext(rows)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scratch',type=Path)
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    if a.save and not a.scratch: p.error('--save requires --scratch')
    docs=collect(a.scratch) if a.scratch else json.loads(lzma.decompress((here/'reports.json.xz').read_bytes()))
    result=tables(docs)
    if a.save:
        a.save.mkdir()
        (a.save/'reports.json.xz').write_bytes(lzma.compress(json.dumps(docs,sort_keys=True).encode(),preset=5))
    for k,v in result.items():
        if a.save: (a.save/k).write_text(v)
        else: assert v==(here/k).read_text(),k
    print('PASS three tag-only layouts, six archived controls, 54 STA views, 672 endpoints per min/max, 9 routed netlist proofs and mode 3 port proof')
    for r in csv.DictReader(io.StringIO(result['addresses.csv'])):
        if r['corner']=='typical' and r['bank']=='short' and r['group']=='read_row':
            print('Plan',r['seed'],'short-bank address setup equivalent in ps',*[r[m+'_ps'] for m in MODES])
if __name__=='__main__': main()
