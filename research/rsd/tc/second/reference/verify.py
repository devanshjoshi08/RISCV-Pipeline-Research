"""Check stock/raw equality and reconstruct the portability sensitivity from all logs."""
import argparse
import csv
from hashlib import sha256
import io
import json
import lzma
from pathlib import Path
import re
from statistics import geometric_mean
from run import HERE,RSD,MODES,GROUPS,STAGES,read

PINS={'stock.h':'38d6ac9cfac2483a83275f2fb295ad7b7a9f2d0efc3bcf787ecb0bf904037da6',
      'cbp2016_tage_sc_l.h':'b5bf16100ca51bdf79377e07241b3dbacec4f810caa66842fa42daf9273b8bc9',
      'cond_branch_predictor_interface.cc':'5105adec1f289538999de7d241f73f19b7e7a705ea71200a89cfa72a435c0fc2',
      'readout.hpp':'d9ab3a8adfb71377f7baae320e5435178c3eba77663c20c9743e6d71e2395bea'}
TAPS='2=6 6=12 9=26 10=26 11=37 12=37 13=54 14=54 15=78 16=78 17=112 18=112 19=161 20=161 21=232 22=232 24=335 26=482 28=695 32=1444 36=3000'
JOBS=[(s,g,m) for s in STAGES for g in GROUPS for m in MODES]


def serialize(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def parse(text,mode,ref):
    def value(key):
        x,=re.findall(r'^'+key+r'\s*=\s*(\d+)\s*$',text,re.M)
        return int(x)
    assert 'Read 2400000 instrs' in text and value('instructions')==2400000
    assert value('PERFECT_BRANCH_PRED')==0 and value('PERFECT_INDIRECT_PRED')==1
    assert value('EPOCH COUNT')==7
    n,errors=map(int,re.search(r'^CondDirect\s+(\d+)\s+(\d+)',text,re.M).groups())
    assert n==int(ref['conditional'])
    ep=[]
    for i,line in enumerate(text.split('EPOCH       Instr')[1].splitlines()[1:8]):
        fields=line.split()
        assert int(fields[0])==i and int(fields[1])==(400000 if i<6 else 0)
        ep.append(tuple(int(fields[j]) for j in (2,4,5,10)))
    assert len(ep)==7 and ep[0][1]==int(ref['warmup_conditional'])
    assert tuple(map(sum,zip(*ep)))==(value('cycles'),n,errors,value('CycWP'))
    assert ep[-1][1:]==(0,0,0)
    result=dict(zip(['cycles','branches','misses','wrong_path'],map(sum,zip(*ep[1:]))))
    result['drain']=ep[-1][0]
    names=['calls','changed','row11','row12','tag']
    stats={}
    if mode=='stock':
        assert 'TC_' not in text
    else:
        assert re.findall(r'^TC_TAPS (.*)$',text,re.M)==[TAPS]
        assert re.findall(r'^TC_G (.*)$',text,re.M)==['40 24 10']
        values=list(map(int,re.search(r'^TC_COUNTS ([0-9 ]+)$',text,re.M)[1].split()))
        assert len(values)==11 and values[0]==MODES.index(mode)-1
        assert n==values[1] and values[6]<=n
        for key,start in [('live_',1),('saved_',6)]:
            x=values[start:start+5]
            assert x[0]>=x[1] and len(set(x[1:]))==1 and (mode!='raw' or x[1]==0)
            stats.update(zip([key+t for t in names],x))
    for key in ['live_','saved_']:
        for col in names:
            result[key+col]=stats.get(key+col,'')
    return ep,result


def fold(v,width):
    out=0
    for i in range(37):
        out^=((v>>i)&1)<<(i%width)
    return out


def mask_table():
    with (HERE.parent/'quantcost/masks.csv').open() as f:
        prior={int(r['first_mismatch_or_64']):r for r in csv.DictReader(f)}
    assert set(prior)==set(range(12,65))
    rows=[]
    for mode in MODES[1:]:
        for n in range(12,65):
            b=0
            if mode=='literal' and n>=32: b=159-min(n,63)
            if mode=='quantized': b=sum(1<<i for i in range(8) if n>=33+4*i)
            if mode!='raw':
                assert b==int(prior[n][mode+'_xor_hex'],16)
            v=b<<24
            di,dt=fold(v,10),fold(v,8)^(fold(v,7)<<1)
            assert bool(b)==bool(di)==bool(di^dt)==bool(dt)
            rows.append(dict(mode=mode,first_mismatch_or_64=n,mask=b,index11=di,index12=di^dt,tag=dt))
    return rows


def report(logs):
    refs=dict(a=read('external/reader.csv'),b=read('cbp-later/inputs.csv'))
    stock=json.loads(lzma.decompress((RSD/'tc/cbp/logs.json.xz').read_bytes()))
    vals={}
    assert set(logs)=={'_'.join(k) for k in JOBS}
    for s,g,m in JOBS:
        text=logs[f'{s}_{g}_{m}']
        ep,result=parse(text,m,refs[s][g])
        if m=='stock':
            assert text==stock[f'{s}_{g}_-1'],(s,g)
            reference=ep
        if m=='raw':
            assert ep==reference
            assert re.sub('^TC_.*\n','',text,flags=re.M)==logs[f'{s}_{g}_stock'],(s,g)
        if m in ('literal','quantized'):
            assert result['branches']==vals[s,g,'raw']['branches']
        if m=='quantized':
            assert result['live_changed']<=vals[s,g,'literal']['live_changed']
        vals[s,g,m]=dict(stage=s,category=g,mode=m,**result)
    summaries=[]
    for stage in ['a','b','ab']:
        for mode in ['literal','quantized']:
            pairs=[(vals[s,g,mode],vals[s,g,'raw']) for s in stage for g in GROUPS]
            def ratio(a,b,drain=0):
                return (a['cycles']-drain*a['drain'])/(b['cycles']-drain*b['drain'])
            def pct(x):
                return f'{100*(geometric_mean(x)-1):.6f}'
            ratios=[ratio(a,b) for a,b in pairs]
            no_drain=[ratio(a,b,1) for a,b in pairs]
            loo=[geometric_mean(ratios[:i]+ratios[i+1:]) for i in range(len(pairs))]
            def delta(k):
                return sum(a[k]-b[k] for a,b in pairs)
            def total(k):
                return sum(a[k] for a,b in pairs)
            summaries.append(dict(stage=stage,mode=mode,windows=len(pairs),cycle_pct=pct(ratios),
                no_drain_pct=pct(no_drain),faster=sum(x<1 for x in ratios),tied=ratios.count(1),
                slower=sum(x>1 for x in ratios),miss_delta=delta('misses'),wrong_path_delta=delta('wrong_path'),
                delta_mpki=f"{delta('misses')/(2000*len(pairs)):.6f}",
                loo_min_pct=f'{100*(min(loo)-1):.6f}',loo_max_pct=f'{100*(max(loo)-1):.6f}',
                full_live=total('live_calls'),full_live_changed=total('live_changed'),
                full_saved=total('saved_calls'),full_saved_changed=total('saved_changed')))
    return {'results.csv':serialize(list(vals.values())),'summary.csv':serialize(summaries),
            'folds.csv':serialize(mask_table())}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scratch',type=Path,help='root containing ref, jobs and probe.log')
    p.add_argument('--save',type=Path,help='write derived evidence to a new scratch directory')
    a=p.parse_args()
    if a.save and not a.scratch: p.error('--save requires --scratch')
    if a.scratch:
        for name,h in PINS.items():
            assert sha256((a.scratch/'ref'/name).read_bytes()).hexdigest()==h,name
        logs={p.parent.name:p.read_text() for p in sorted((a.scratch/'jobs').glob('*/sim.log'))}
        probe=(a.scratch/'probe.log').read_bytes()
    else:
        logs=json.loads(lzma.decompress((HERE/'logs.json.xz').read_bytes()))
        probe=(HERE/'probe.log').read_bytes()
    assert sha256((HERE/'readout.hpp').read_bytes()).hexdigest()==PINS['readout.hpp']
    out=report(logs)
    assert len(probe.decode().splitlines())==3
    for mode,(n,k) in enumerate([(1,1),(33,33),(9,8)]):
        assert probe.decode().splitlines()[mode]==f'PASS mode={mode} trials=1060 masks={n} row11={n} row12={n} tag={k}'
    out.update({'logs.json.xz':lzma.compress(json.dumps(logs,sort_keys=True).encode()),'probe.log':probe})
    if a.save: a.save.mkdir()
    for name,data in out.items():
        if a.save: (a.save/name).write_bytes(data)
        elif name=='logs.json.xz': assert json.loads(lzma.decompress((HERE/name).read_bytes()))==logs
        else: assert data==(HERE/name).read_bytes(),name
    print('PASS 48 logs, 12 stock and raw matches, 3180 synthetic ring checks')
    print(out['summary.csv'].decode(),end='')


if __name__=='__main__':
    main()
