"""Validate every setup and hold endpoint, including outputs, against the worst-path reports."""
import csv
import re
from decimal import Decimal
from summarize import DESIGNS, csvout, read

with open('paths.csv') as table:
    reference={(r['design'],r['lib'],r['group']):r for r in csv.DictReader(table)
               if r['stage']=='fixed' and r['group'] in ('setup','hold','internal')}

out=[]
for d in DESIGNS:
    reports=read(d,'endpoints.log')
    assert 'Error:' not in reports and '[ERROR' not in reports
    expected=None
    pieces=re.findall(r'^ENDPOINTS (\S+) (\S+) (\S+)\n(.*?)^END$',reports,re.M|re.S)
    assert len(pieces)==6
    for design,view,mode,block in pieces:
        assert design==d
        checks=[row.split() for row in block.splitlines()[2:] if row.split()]
        assert len(checks)==4790
        pins={end for _,_,end,_,_ in checks}
        assert len(pins)==len(checks)
        if expected is None: expected=pins
        assert expected==pins
        bygroup={k:[] for k in ('lookup','controller','frontend','output')}
        for start,_,pin,kind,slack in checks:
            group=pin.split('/')[0] if '/' in pin else 'output'
            if group=='output':
                assert kind=='(output)' and re.fullmatch(r'(direction|history)_q\[\d+\]',pin)
            else:
                assert pin.endswith('/D') and kind.startswith('(DFF_X')
            bygroup[group].append(Decimal(slack)*1000)
        assert list(map(len,bygroup.values()))==[4096,32,630,32]
        all_slacks=sum(bygroup.values(),[])
        key='setup' if mode=='max' else 'hold'
        ref=reference[d,view,key]
        assert Decimal(ref['slack_ps'])==min(all_slacks)
        assert checks[0][2].removesuffix('/D')==ref['end']
        if key=='setup':
            assert min(bygroup['output'])>Decimal(reference[d,view,'internal']['slack_ps'])
        if key=='setup' and view=='slow':
            directions=set(re.search(r'^set direction_q \[get_cells \{([^}]+)',read(d,'groups.tcl'),re.M)[1].split())
            ctrl={x[2].removesuffix('/D') for x in checks if x[2].startswith('controller/') and Decimal(x[4])<0}
            assert len(directions)==2 and directions==ctrl
        failing=[x for x in all_slacks if x<0]
        out.append(dict(design=d,lib=view,check=key,endpoints=len(all_slacks),
                        worst_slack_ps=f'{min(all_slacks):.3f}',
                        violating_endpoints=len(failing),sum_negative_slack_ps=f'{sum(failing):.3f}',
                        **{k+'_failures':sum(x<0 for x in v) for k,v in bygroup.items()}))
assert {(r['design'],r['lib'],r['check']) for r in out}=={k for k in reference if k[2]!='internal'}
csvout('endpoints.csv',out)
