"""Check the independent RC perturbation experiment against the nominal corner reports."""
import csv
import re
from summarize import DESIGNS, csvout, read, result

with open('paths.csv') as table:
    baseline={(r['design'],r['group']):r for r in csv.DictReader(table)
               if r['stage']=='fixed' and r['lib']=='cells'}

rows=[]
for d in DESIGNS:
    data=read(d,'rc.log')
    assert 'Error:' not in data and '[ERROR' not in data
    runs=dict(re.findall(r'^WIRE_SCALE ([\d.]+)\n(.*?)(?=^WIRE_SCALE |\Z)',data,re.M|re.S))
    assert set(runs)=={'0.8','1.0','1.2'}
    for scale,block in sorted(runs.items()):
        checks=block.split('END\n')[-1]
        slew,_,cap=checks.partition('max capacitance')
        violations={line.split()[0] for line in checks.splitlines() if '(VIOLATED)' in line}
        row=dict(design=d,wire_R_C_scale=scale,cap_violations=cap.count('(VIOLATED)'),
                 slew_violations=slew.count('(VIOLATED)'))
        paths=dict(re.findall(r'^PATH (\w+)\n(.*?)(?=^PATH |^END$)',block,re.M|re.S))
        assert set(paths)=={'setup','hold','internal','feedback','restore'}
        for name,body in paths.items():
            record=result(d,'rc','cells',name,body)
            assert 'ideal' not in body
            if name=='feedback': assert 'fetch_h[' in body
            if name=='restore': assert 'saved_h[' in body
            if scale=='1.0':
                for field in ('start','end','slack_ps'):
                    assert record[field]==baseline[d,name][field],(d,name,field,record[field],baseline[d,name][field])
            flagged=violations & set(re.findall(r' [v^] (\S+) \(',body))
            if name=='hold': row['hold_slack_ps']=record['slack_ps']
            else: row[name+'_period_ps']=record['period_ps']
            row[name+'_flagged_pins']=len(flagged)
        rows.append(row)
csvout('rc_sweep.csv',rows)
