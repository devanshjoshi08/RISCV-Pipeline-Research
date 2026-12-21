"""Attach identical registered boundaries and five SoomRV tag compares to earlier maps."""
from pathlib import Path
import hashlib,json,sys,collections
HERE=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Enable assertions')
PINS={'raw':'09803b84f51424af284d6b0c27456b153a6c5b0ed508228a47faff7129345242',
      'window':'c3d9b797f6a002aa596d542e705da94245249c8f26e4b1dc8927df0afd890818',
      'literal':'e39c7d50c4ddf44e372a3233621bab27487aa8704b163bbd5fd20e1810949f76'}


def generate(root,arm,seed=314):
    source=root/(arm+'.json')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==PINS[arm]
    net=json.loads(source.read_text())['modules']['mapped_'+arm]
    arg={k:['n'+str(i) for i in p['bits']] for k,p in net['ports'].items()}
    inputs=['clk']
    outputs=[]
    wires=set()
    instances=[]
    def gate(typ,name,**pins):
        wires.update(pins.values())
        instances.append(f'  {typ} {name} ('+', '.join(f'.{k}({v})' for k,v in pins.items())+');')
    def ff(name,d,q):
        gate('DFF_X1',name,D=d,Q=q,CK='clk')
    def hold(name,d,q,en='valid'):
        gate('MUX2_X1','mux_'+name,A=q,B=d,S=en,Z='take_'+name)
        ff(name,'take_'+name,q)
    def launch(name,q):
        inputs.append('in_'+name)
        ff(name,'in_'+name,q)
    def observe(name,d):
        outputs.append('out_'+name)
        ff(name,d,'out_'+name)
    used={i for cell in net['cells'].values() for i, in cell['connections'].values()}
    for k,port in net['ports'].items():
        if port['direction']=='input':
            for j,b in enumerate(port['bits']):
                assert (b not in used)==(k in ('IN_predAddr','IN_writeAddr') and j>=24)
    for j,(n,cell) in enumerate(net['cells'].items()):
        assert not ('FF' in cell['type'] or 'LAT' in cell['type'])
        gate(cell['type'],f'logic_{j}',**{k:'n'+str(i) for k,(i,) in cell['connections'].items()})
    for prefix,argname,count in [('Saved','saved',64),('ReadPC','IN_predAddr',24),('WritePC','IN_writeAddr',24),('Ctl','ctl',20)]:
        for i,q in enumerate(arg[argname][:count]):
            launch(f'{prefix}_{i}', 'btb_taken' if prefix=='Ctl' and i==7 else q)
    launch('Enable','valid')
    launch('Reset','reset')
    gate('INV_X1','invReset',A='reset',ZN='normal')
    gate('OR2_X1','historyEnable',A1='valid',A2=arg['ctl'][0],ZN='advance')
    for i,(q,d) in enumerate(zip(arg['history'],arg['updated'])):
        gate('MUX2_X1',f'holdH_{i}',A=q,B=d,S='advance',Z=f'step_{i}')
        gate('AND2_X1',f'clearH_{i}',A1='normal',A2=f'step_{i}',ZN=f'next_{i}')
        ff(f'H_{i}',f'next_{i}',q)
        observe(f'Capture_{i}',q)
    for i in range(6):
        inputs.append(f'vote_{i}')
        hold(f'Vote_{i}',f'vote_{i}',f'dir_{i}')
    pred='dir_0'
    for k,h in enumerate([4,8,16,32,64]):
        r=arg['read_keys'][17*k:17*k+17]
        w=arg['write_keys'][17*k:17*k+17]
        for i in range(8): observe(f'R{h}_{i}',r[i])
        for i in range(17): observe(f'W{h}_{i}',w[i])
        for i in range(9):
            mem=f'tag_{h}_{i}'
            inputs.append(mem)
            a,b=f'stored_{h}_{i}',f'wanted_{h}_{i}'
            hold(f'A{h}_{i}',mem,a)
            hold(f'B{h}_{i}',r[i+8],b)
            gate('XNOR2_X1',f'eq_{h}_{i}',A=a,B=b,ZN=f'match_{h}_{i}')
        for i in range(3):
            gate('AND3_X1',f'three_{h}_{i}',**{'A'+str(t+1):f'match_{h}_{i*3+t}' for t in range(3)},ZN=f'trip_{h}_{i}')
        gate('AND3_X1',f'all_{h}',A1=f'trip_{h}_0',A2=f'trip_{h}_1',A3=f'trip_{h}_2',ZN=f'hit_{h}')
        gate('MUX2_X1',f'select_{h}',A=pred,B=f'dir_{k+1}',S=f'hit_{h}',Z=f'pick_{h}')
        pred=f'pick_{h}'
    gate('OR2_X1','taken',A1='btb_taken',A2=pred,ZN=arg['ctl'][7])
    assert len(inputs)==186 and len(outputs)==189
    decl=lambda kind,names:[f'  {kind} {x};' for x in names]
    text=['module slice(\n  '+',\n  '.join(inputs+outputs)+');']+decl('input',inputs)+decl('output',outputs)
    text+=decl('wire',sorted(wires-set(inputs+outputs)))+instances+['endmodule']
    d=Path(arm); d.mkdir(exist_ok=True)
    (d/'input.v').write_text('\n'.join(text)+'\n')
    pins=[]
    for i,name in enumerate(sorted(inputs+outputs,key=lambda n:hashlib.sha256(f'{seed}|{n}'.encode()).digest())):
        track=22+4*(i//4)
        edge=116 if i%2 else 0
        layer,x,y=(5,edge,.07+.28*track) if i%4<2 else (6,.095+.28*track,edge)
        pins.append(f'place_pin -pin_name {name} -layer metal{layer} -location {{{x:.3f} {y:.3f}}} -force_to_die_boundary')
    (d/'fixed.tcl').write_text('\n'.join(pins)+'\n')
    print(arm,len(instances),sum('DFF_X1' in line for line in instances))


if __name__=='__main__':
    seed=int(sys.argv[2]) if len(sys.argv)>2 else 314
    for arm in (sys.argv[3:] or (['raw','literal','window'] if seed==314 else ['raw','literal'])):
        generate(Path(sys.argv[1]),arm,seed)
