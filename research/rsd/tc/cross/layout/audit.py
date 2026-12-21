"""Rebuild area, timing, endpoint, electrical and physical check tables from saved reports."""
from pathlib import Path
from hashlib import sha256
import argparse,collections,csv,io,json,lzma,re
from slice import HERE,PINS

SEEDS=(314,315,316)
ARMS=('raw','literal','window')
CORNERS=('typical','fast','slow')
FULL={(s,m) for s in SEEDS for m in ARMS}
ALL=[(s,m) for s in SEEDS for m in ARMS]
LABELS='setup hold internal history checkpoint restored controls direction feedback feedback32 feedback64 match32 match64 saved32 history32 read4 train4 read8 train8 read16 train16 read32 read64 tag32 index32 train32 train64 train update boundary'.split()


def csvtext(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue()


def fingerprint(s): return sha256(s.encode()).hexdigest()


def read_geometry(root,net):
    d=(root/'final.def').read_text()
    s=(root/'final.spef').read_text()
    assert 'DIEAREA ( 0 0 ) ( 232000 232000 ) ;' in d and 'UNITS DISTANCE MICRONS 2000 ;' in d
    segments=d.split('\nNETS ')[1].split('END NETS')[0]
    names=set(re.findall(r'^    - (\w+) ',segments,re.M))
    assert len(names)==int(segments.split()[0])==len(re.findall(r'^      \+ ROUTED',segments,re.M))
    assert all(' + ROUTED ' in r for r in segments.split('\n    - ')[1:])
    cells=d.split('\nCOMPONENTS ')[1].split('END COMPONENTS')[0]
    instances=set(re.findall(r'^    - (\w+) (\w+) ',cells,re.M))
    assert len(instances)==int(cells.split()[0])==cells.count('+ PLACED')
    assert instances==set((b,a) for a,b in re.findall(r'^ (\w+_X\d+) (\w+) \(',net,re.M))
    mapping=dict(re.findall(r'^\*(\d+) (\w+)\s*$',s,re.M))
    annotated={mapping[i] for i in re.findall(r'^\*D_NET \*(\d+)',s,re.M)}
    assert names==annotated and len(names)==s.count('*D_NET ')==s.count('*END')
    assert len(names)==s.count('\n*RES\n')
    assert set(re.findall(r'^\*P (\w+) ',s,re.M))==set(re.findall(r'^ (?:input|output) (\w+);',net,re.M))
    actual=collections.defaultdict(set)
    for typ,inst,pins in re.findall(r'^ (\w+_X\d+) (\w+) \(([^;]+)\);',net,re.M):
        for pin,v in re.findall(r'\.(\w+)\((\w+)\)',pins): actual[v].add(inst+':'+pin)
    for v in re.findall(r'^ (?:input|output) (\w+);',net,re.M): actual[v].add(v)
    assert set(actual)==names
    for chunk in s.split('\n*D_NET *')[1:]:
        name=mapping[chunk.split()[0]]
        x={mapping[i]+':'+pin for i,pin in re.findall(r'^\*I \*(\d+):(\w+) ',chunk,re.M)}
        x.update(re.findall(r'^\*P (\w+) ',chunk,re.M))
        assert x==actual[name] and len(x)>=2,name
    return dict(nets=len(names),instances=len(instances),connections=sum(map(len,actual.values())),def_sha256=fingerprint(d),
                spef_sha256_without_date=fingerprint(re.sub(r'^\*DATE.*$','',s,flags=re.M)))


def collect(root):
    files=('place.log','global.v','pins.tcl','input.v')
    extra=('connect.log','route.log','final.v','proof.log','drc.rpt')
    data={}
    for s,m in ALL:
        d=root/f'seed{s}'/m
        has=(s,m) in FULL
        suffixes=['global','final'] if has else ['global']
        reports=files+(extra if has else ())+tuple(f'{phase}_{corner}.log' for phase in suffixes for corner in CORNERS)
        logs={f:(d/f).read_text() for f in reports}
        if has: logs['geometry']=read_geometry(d,logs['final.v'])
        data[f'{s}_{m}']=logs
    data['maps']={n:(root/'mapped'/n).read_text() for n in ('map.log','cost.csv','paths.csv')}
    for m,h in PINS.items():
        assert sha256((root/'mapped'/(m+'.json')).read_bytes()).hexdigest()==h
    data['source']={f.name:fingerprint(f.read_text()) for f in sorted(HERE.iterdir())
                    if f.suffix in ('.tcl','.py','.sh') and f.name!='audit.py'}
    return data


def parse_sta(key,log,net,paths,summary):
    assert 'OpenROAD e1af4a192d' in log and '[ERROR' not in log and '[WARNING' not in log
    assert 'START_CHECK_SETUP\nCOVERAGE 185 189 483 1\n' in log
    assert 'GROUPS 64 64 96 17 17 85 85 20' in log
    assert 'Found 0 partially unannotated drivers.' in log
    matches=re.search(r'Found (\d+) unannotated drivers.\n(.*?)Found 0 partially',log,re.S)
    unc=set(matches[2].split())
    flops=set(re.findall(r'^ DFF_X1 (\w+) \(',net,re.M))
    assert len(flops)==483
    assert '.QN(' not in net
    dummy={name+('/ZN' if typ.startswith('INV') else '/Z')
           for typ,name in re.findall(r'^ (\w+) (clkload\d+) \(\.A\(\w+\)\);',net,re.M)}
    assert len(unc)==int(matches[1]) and unc=={k+'/QN' for k in flops}|dummy
    targets={f+'/D' for f in flops}|set(re.findall(r'^ output (\w+);',net,re.M))
    assert len(targets)==672
    endpoint={}
    for delay in ('min','max'):
        body=log.split('ENDPOINTS '+delay+'\n')[1].split('\n\n')[0]
        rows=[r.split() for r in body.splitlines()[2:]]
        assert len(rows)==len(targets) and set(r[2] for r in rows)==targets
        endpoint[delay]=[float(r[-1]) for r in rows]
    assert 'END_TIMING\nEND_RULES' in log
    blocks=re.split(r'^TIMING (\w+)$',log,flags=re.M)
    assert blocks[1::2]==LABELS
    view={}
    for name,t in zip(LABELS,blocks[2::2]):
        first=re.search(r'^Startpoint: (\w+)',t,re.M)[1]
        last=re.search(r'^Endpoint: (\w+)',t,re.M)[1]
        slack=float(re.search(r'([-\d.]+)\s+slack \(',t)[1])
        val=(slack if name=='hold' else 1.8-slack)*1000
        if name in ('hold','setup'):
            assert abs(slack-min(endpoint['min' if name=='hold' else 'max']))<1.1e-6
        if name.startswith(('feedback','match')) or name=='direction': assert 'select_64/Z' in t
        paths.append(dict(**key,group=name,start=first,end=last,slack_ps=f'{1000*slack:.3f}',setup_equivalent_ps='' if name=='hold' else f'{val:.3f}'))
        view[name]=f'{val:.3f}'
    summary.append(dict(**key,**{k+'_ps':view[k] for k in ('setup','hold','history','restored','controls','feedback','feedback32','read4','read8','read16','read32','read64','train','update')},
                        failing_setup=sum(x<0 for x in endpoint['max']),failing_hold=sum(x<0 for x in endpoint['min']),
                        endpoints=len(targets),unused_drivers=len(unc),partial=0,electrical_violations=0))


def report(data,group=ALL):
    coverage=[]; layouts=[]; paths=[]; summary=[]
    for f,h in data['source'].items():
        assert fingerprint((HERE/f).read_text())==h,f
    maps=data['maps']
    for f in ('cost.csv','paths.csv'):
        src=(HERE.parent.parent/'second/quantcost'/f).read_text()
        assert maps[f].startswith(src)
    costs={r['design']:r for r in csv.DictReader(io.StringIO(maps['cost.csv']))}
    assert 'ERROR:' not in maps['map.log']
    for s,m in group:
        case=dict(seed=s,design=m)
        rec=data[f'{s}_{m}']
        p=rec['place.log']
        assert 'OpenROAD e1af4a192d' in p and '[ERROR' not in p
        assert rec['pins.tcl']==data[f'{s}_raw']['pins.tcl'] and rec['pins.tcl'].count('place_pin -pin_name ')==377
        assert set(re.findall(r'place_pin -pin_name \{(\w+)\}',rec['pins.tcl']))=={'VDD','VSS'}|set(re.findall(r'^  (?:input|output) (\w+);',rec['input.v'],re.M))
        assert rec['input.v']==data[f'314_{m}']['input.v']
        assert 'Core area:                        11112.150 um^2' in p
        assert re.search(r'^Total\s+\d+\s+\d+\s+[.\d]+%\s+0 /\s+0 /\s+0$',p,re.M)
        starts,ends=[int(x) for x in re.findall(r'^  Total\s+(\d+)\s+[.\d]+$',p,re.M)]
        assert starts==780+int(costs[m]['gates'])
        initial=float(re.search(r'Total instances area:\s+([.\d]+)',p)[1])
        assert abs(initial-float(costs[m]['area_um2'])-2660.532)<.001
        placed=re.findall(r'^  Total\s+\d+\s+([.\d]+)$',p,re.M)[-1]
        glength=re.findall(r'Total wirelength: (\d+) um',p)[-1]
        nets=int(re.findall(r'Routed nets: (\d+)',p)[-1])
        final_wl=drc=rounds=''
        if (s,m) in FULL:
            conn=rec['connect.log']
            assert 'ROUTED 1' in conn and 'ERROR' not in conn
            assert all(f'All shapes on net {rail} are connected.' in conn for rail in ('VDD','VSS'))
            db={k:rec['geometry'][k] for k in ('nets','instances','connections','def_sha256','spef_sha256_without_date')}
            assert (db['nets'],db['instances'])==(nets,ends)
            r=rec['route.log']
            assert '[ERROR' not in r and 'OpenROAD e1af4a192d' in r
            seq=re.findall(r'Number of violations = (\d+)\.',r)
            rounds=len(seq)
            drc=int(seq[-1])
            assert drc==0 and rec['drc.rpt']==''
            assert int(re.search(r'Extract (\d+) nets,',r)[1])==nets
            lengths=re.findall(r'^metal\d+\s+([.\d]+)um\s+\d+%',r,re.M)
            assert len(lengths)>=4
            final_wl=f'{sum(map(float,lengths)):.2f}'
            proof=rec['proof.log']
            assert proof.count('Import show expression:')==669
            assert proof.count('SAT proof finished - no model found: SUCCESS!')==1 and 'ERROR:' not in proof
            assert rec['global.v'].replace(',\n    VDD,\n    VSS);',');').replace(' inout VDD;\n inout VSS;\n','')==rec['final.v']
            coverage.append(dict(**case,**db,netlist_sha256=fingerprint(rec['final.v']),pin_sha256=fingerprint(rec['pins.tcl']),sat='PASS'))
        layouts.append(dict(**case,map_um2=costs[m]['area_um2'],mapped_gates=costs[m]['gates'],abc_ps=costs[m]['delay_ps'],
                         total_input_um2=f'{initial:.3f}',after_cts_and_route_um2=placed,instances=ends,global_um=glength,
                         detailed_um=final_wl,nets=nets,drt_iterations=rounds,drt_violations=drc))
        for stage in (('global','final') if (s,m) in FULL else ('global',)):
            for corner in CORNERS:
                key=dict(**case,stage=stage,corner=corner)
                parse_sta(key,rec[f'{stage}_{corner}.log'],rec[stage+'.v'],paths,summary)
    paired=[]
    for r in summary:
        if r['design']=='raw': continue
        base,=[q for q in summary if q['design']=='raw' and all(q[k]==r[k] for k in ['seed','corner','stage'])]
        delta={k+'_delta_ps':f'{float(r[k+"_ps"])-float(base[k+"_ps"]):.3f}'
               for k in ('setup','feedback','restored','read4','read8','read16','read32','read64','train')}
        ratio=float(r['setup_ps'])/float(base['setup_ps'])
        paired.append(dict(seed=r['seed'],design=r['design'],stage=r['stage'],corner=r['corner'],
                           raw_ps=base['setup_ps'],variant_ps=r['setup_ps'],setup_change_pct=f'{100*(ratio-1):.5f}',**delta))
    return {'logic.csv':maps['cost.csv'],'paired.csv':csvtext(paired),'physical.csv':csvtext(layouts),'geometry.csv':csvtext(coverage),'paths.csv':csvtext(paths),'summary.csv':csvtext(summary)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scratch',type=Path)
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    if a.save and not a.scratch: p.error('--save requires --scratch')
    logs=collect(a.scratch) if a.scratch else json.loads(lzma.decompress((HERE/'reports.json.xz').read_bytes()))
    result=report(logs)
    if a.save:
        a.save.mkdir()
        (a.save/'reports.json.xz').write_bytes(lzma.compress(json.dumps(logs,sort_keys=True).encode(),preset=5))
    for k,v in result.items():
        if a.save: (a.save/k).write_text(v)
        else: assert v==(HERE/k).read_text(),k
    print('PASS 9 global placements, 9 detailed routes, 54 timing views, 672 endpoints per min/max, 9 routed SAT miters')
    print(result['physical.csv'],end='')


if __name__=='__main__': main()
