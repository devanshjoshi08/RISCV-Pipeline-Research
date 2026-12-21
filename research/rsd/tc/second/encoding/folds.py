"""Create three dedicated netlists. No experiment selector is present."""
from pathlib import Path
import json
from hashlib import sha256
columns=Path(__file__).resolve().parents[1]/'fold/columns.json'
coeffs=json.loads(columns.read_text())
print('columns.json SHA-256',sha256(columns.read_bytes()).hexdigest())
assert set(coeffs)=={'stride','code','shuffled'}
assert coeffs['stride']==[(1<<(k//5)) if k%5==0 else 0 for k in range(40)]
assert sorted(coeffs['shuffled'])==sorted(coeffs['code'])
for name,byte in coeffs.items():
    assert len(byte)==40 and all(isinstance(b,int) and 0<=b<=255 for b in byte)
    masks=[sum(((b>>i)&1)<<k for k,b in enumerate(byte)) for i in range(8)]
    for k,b in enumerate(byte): assert b==sum(((m>>k)&1)<<i for i,m in enumerate(masks))
    print(name, 'row masks low to high',*[f'{m:010x}' for m in masks], 'row weights',*[m.bit_count() for m in masks])
    for root,prefix in [('cone.sv',''),('simcone.sv','sim_')]:
        s=Path(root).read_text().replace('module cone #(parameter integer MODE=0)',f'module fold_{name}')
        start=s.index('    localparam tc_p12_enabled')
        stop=s.index('    typedef logic [63:0]',start)
        s=s[:start]+"    localparam tc_p12_enabled = 1'b0;\n"+s[stop:]
        start=s.index('// Derive the exact W=32')
        stop=s.index('endfunction',start)+len('endfunction')
        lines=['function automatic logic [31:0] tc_fold(input logic [63:0] h);',
               '    tc_fold[23:0]=h[23:0];']
        for i,m in enumerate(masks):
            lines.append(f"    tc_fold[{24+i}]=^(h[63:24]&40'h{m:010x});")
        lines.append('endfunction')
        s=s[:start]+'\n'.join(lines)+s[stop:]
        start=s.index('        assign tc_pred_view[tc_i] = tc_short_enabled')
        stop=s.index('    end else begin : tc_unmodified',start)
        s=s[:start]+'''        assign tc_pred_view[tc_i] = {IN_predHistory[63:32],tc_fold(IN_predHistory)};
        assign tc_write_view[tc_i] = {IN_writeHistory[63:32],tc_fold(IN_writeHistory)};
'''+s[stop:]
        assert all(x not in s for x in ['tc_local','tc_short_enabled','tc_project32','MODE'])
        Path(prefix+'fold_'+name+'.sv').write_text(s)
