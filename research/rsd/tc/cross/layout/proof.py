"""Cut all 483 DFFs and check all next-state, output and clock equations against an independent model."""
from pathlib import Path
import os,re,hashlib,subprocess,sys
from slice import HERE

def wires(q,prefix,width):
    return '{'+','.join(q[prefix+'_'+str(i)] for i in reversed(range(width)))+'}'


def miter(src,arm):
    text=Path(src).read_text()
    assert arm in ('raw','literal','window') and not re.search(r'\bassign\b',text)
    ins=set(re.findall(r'\binput (\w+);',text))
    outs=set(re.findall(r'\boutput (\w+);',text))
    assert len(ins)==186 and len(outs)==189
    ff={}
    def cut(match):
        name=match[1]
        con=dict(re.findall(r'\.(\w+)\((\w+)\)',match[2]))
        assert set(con)=={'Q','CK','D'} and name not in ff
        ff[name]=con
        return 'assign '+con['Q']+'=state_'+name+';'
    body=re.sub(r'\bDFF_X1\s+(\w+)\s*\(([^;]+)\);',cut,text.split(';',1)[1].split('endmodule')[0])
    assert len(ff)==483 and 'DFF' not in body
    q={x:'state_'+x for x in ff}
    ports=sorted(ins)+sorted(q.values())
    lines=['module check('+','.join('input '+x for x in ports)+',output bad);',
           re.sub(r'\binput (\w+);','',body).replace('output ','wire ')]
    # Independent direction and recovery equations, in the raw-controller cone convention.
    expected={}
    def enabled(name,v): expected[name]=f'(state_Enable ? {v} : {q[name]})'
    for k in range(6):
        enabled('Vote_'+str(k),'vote_'+str(k))
    direction='state_Vote_0'
    for k,h in enumerate([4,8,16,32,64]):
        for j in range(9):
            enabled(f'A{h}_{j}',f'tag_{h}_{j}')
        match='('+wires(q,f'A{h}',9)+'=='+wires(q,f'B{h}',9)+')'
        direction=f'({match} ? state_Vote_{k+1} : {direction})'
    lines+=['wire taken_bit=state_Ctl_7 | '+direction+';',
            'wire [19:0] c='+wires(dict(q,Ctl_7='taken_bit'),'Ctl',20)+';',
            'wire [63:0] s='+wires(q,'Saved',64)+', h='+wires(q,'H',64)+';',
            'wire [23:0] p='+wires(q,'ReadPC',24)+', t='+wires(q,'WritePC',24)+';',
            """wire [63:0] first=c[1] && c[16:14]>c[13:11] ? {s[62:0],c[2]} : s;
wire [63:0] repaired=c[10:8]>=1 && c[10:8]<=4 ? {first[62:0],~c[8]} : first;
wire [63:0] r=c[0] ? repaired : c[4] && c[5] && !c[6] ? {h[62:0],c[7]} : h;
wire [63:0] w=c[1] && c[3] && c[19:17]>c[13:11] ? {s[62:0],c[2]} : s;
wire [63:0] next_h=state_Reset ? 64'b0 : state_Enable || c[0] ? r : h;"""]
    lines.append((HERE.parent.parent/'second/quantcost/oracle.svh').read_text())
    for j in range(64):
        expected[f'H_{j}']=f'next_h[{j}]'
        expected[f'Capture_{j}']=f'h[{j}]'
    for n in ins:
        if n.startswith('in_'): expected[n[3:]]=n
    for size in [4,8,16,32,64]:
        for pre,pc in [('r','p'),('w','t')]:
            u=f'{pre}{size}'
            v=f'oracle_literal({pre})' if arm=='literal' and size==32 else f'{pre}[{size-1}:0]'
            lines.append(f'wire [{size-1}:0] {u}={v};')
            lines.append(f'wire [{size-1}:0] delta_{u}={u}^{{{u}[0],{u}[{size-1}:1]}};')
            for j in range(17):
                tag=j>=8
                pos=j-8 if tag else j
                prefix='delta_'+u if tag else u
                sels=[f'{prefix}[{i}]' for i in range(pos,size,9 if tag else 8)]
                sels+=[f'{pc}[{i}]' for i in ([pos] if tag else range(pos,24,8))]
                if arm=='window' and size<=16 and j in (7,16):
                    sels.append(f'({pre}[{2*size-1}:{size}]=={pre}[{size-1}:0])')
                value='('+'^'.join(sels)+')'
                if pre=='w': expected[f'W{size}_{j}']=value
                elif tag: enabled(f'B{size}_{pos}',value)
                else: expected[f'R{size}_{j}']=value
    assert set(expected)==set(ff),set(expected)^set(ff)
    checks=[f"({c['D']}!={expected[k]})" for k,c in ff.items()]
    checks+=[f"({c['CK']}!=clk)" for c in ff.values()]
    checks+=[f"({y}!={q[y[4:]]})" for y in sorted(outs)]
    lines+=['assign bad=|{'+',\n'.join(checks)+'};','endmodule']
    Path('oracle.sv').write_text('\n'.join(lines)+'\n')


def main():
    arm=Path.cwd().name
    assert hashlib.sha256(Path('../tech/cells.v').read_bytes()).hexdigest()=='3268f319894409e0ecd0195344accaf068fbd47ff8ad870e4cf806ce5c274139'
    # OR drops unconnected supply terminals when serializing with the restored DB.
    a,b=[Path(k+'.v').read_text() for k in ('global','final')]
    assert a.replace(',\n    VDD,\n    VSS);',');').replace(' inout VDD;\n inout VSS;\n','')==b
    miter('final.v',arm)
    Path('cells.v').write_bytes(Path('../tech/cells.v').read_bytes())
    Path('proof.ys').write_text('''read_verilog -sv cells.v oracle.sv
prep -top check -flatten
opt -full
check -assert
sat -verify -prove bad 0 -show-inputs
''')
    with open('proof.log','w') as out:
        subprocess.run([os.environ.get('YOSYS','yowasp-yosys'),'-Q','-s','proof.ys'],
                       stdout=out,stderr=subprocess.STDOUT,check=True)
    assert Path('proof.log').read_text().count('SAT proof finished - no model found: SUCCESS!')==1
    print('PASS',Path.cwd().parent.name,arm,'483 next-state, 483 clock and 189 output equations')


if __name__=='__main__': main()
