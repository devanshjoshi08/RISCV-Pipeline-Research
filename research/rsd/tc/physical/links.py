"""Compare every nonbuffer instance and driver after OpenROAD, including the clock."""
from collections import Counter
import json
from pathlib import Path
import re
import sys
import subprocess

def checked_json(files,d,name):
    p=Path(d)/(name+'.json')
    script='read_verilog -lib cells.v; read_verilog '+files+'; hierarchy -check -top predictor; flatten -noscopeinfo; write_json '+str(p)
    subprocess.run([sys.argv[1],'-Q','-p',script], stdout=(Path(d)/(name+'.log')).open('w'),check=True)
    return json.loads(p.read_text())['modules']['predictor']

def pins(net):
    drivers={}
    consumers={}
    buffers={}
    dummies=0
    logic={}
    def driver(bit,src):
        assert bit not in drivers,(bit,src,drivers.get(bit))
        drivers[bit]=src
    for k,p in net['ports'].items():
        for idx,bit in enumerate(p['bits']):
            label=(k,idx)
            if p['direction']=='input': driver(bit,label)
            else: consumers[label]=bit
    for k,cell in net['cells'].items():
        k=re.sub(r'^(lookup|controller|frontend)\.',r'\1/',k)
        typ=re.sub('_X[0-9]+$','',cell['type'])
        con={p:bit for p,(bit,) in cell['connections'].items()}
        if re.fullmatch('clkload[0-9]+',k):
            assert typ in ('BUF','CLKBUF','INV') and set(con)=={'A'}, (k,con)
            dummies+=1
            continue
        if typ in ('BUF','CLKBUF'):
            assert set(con)=={'A','Z'},(k,con)
            buffers[con['Z']]=con['A']
            continue
        if typ in ('LOGIC0','LOGIC1'):
            driver(con['Z'],typ[-1])
            continue
        assert k not in logic
        logic[k]=typ
        for pin,bit in con.items():
            if pin in {'Q','QN','Z','ZN'}: driver(bit,(k,pin))
            else: consumers[k,pin]=bit
    endpoints={}
    for pin,bit in consumers.items():
        walk=[]
        while bit in buffers:
            assert bit not in walk
            walk.append(bit)
            bit=buffers[bit]
        if bit in ('0','1'): endpoints[pin]=bit
        else:
            assert bit in drivers,(pin,bit)
            endpoints[pin]=drivers[bit]
    print('nonbuffer',len(logic),'flops',Counter(logic.values())['DFF'],'endpoint pins',len(endpoints),
          'buffers',len(buffers),'clock dummy loads',dummies)
    return logic,endpoints

for d in sys.argv[3:]:
    print('CHECK',d,sys.argv[2])
    before=pins(checked_json('top.v glue.v table_fixed.v '+d+'.v',d,'before'))
    after=pins(checked_json(d+'/'+sys.argv[2]+'.v',d,'after'))
    for x,y in zip(before,after):
        diffs=[(k,x.get(k),y.get(k)) for k in set(x)|set(y) if x.get(k)!=y.get(k)]
        assert not diffs,(len(diffs),diffs[:4])
    print('PASS same modeled signal drivers on every nonbuffer input and primary output')
