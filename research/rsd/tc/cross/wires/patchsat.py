"""Compare mode 3 in the core patch with the static six XORs on arbitrary native keys."""
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,sys
here=Path(__file__).resolve().parent
route=here.parent/'route'

def generate():
    assert '+window=3' in json.loads((route/'modes.json').read_text())['tag']
    tree=Path('controller')
    shutil.copytree('slice',tree)
    (tree/'sim').mkdir()
    shutil.copyfile(here.parent.parent/'second/core/study.cpp',tree/'sim/study.cpp')
    subprocess.run([sys.executable,'-B',route/'patch.py',tree],check=True)
    text=(tree/'src/TagePredictor.sv').read_text()
    block=text[text.index('        if (i==0 && tc_window!=0) begin'):text.index('\n    end\nend\n\nreg[7:0] random;')]
    Path('core_delta.sv').write_text(block+'\n')
    # All short banks execute once at fixed mode 3. Lower procedural local
    # initializers to independent wires in their own scope.
    guard=r'        if \(i==(\d) && tc_window!=0\) begin\n(.*?)\n        end'
    bodies=re.findall(guard,block,re.S)
    assert re.sub(guard,'',block,flags=re.S).strip()==''
    assert [i for i,body in bodies]==list('001122')
    cone=Path('cone.sv').read_text()
    tag=Path('tag.sv').read_text()
    at=cone.rindex('end',0,cone.index('for(genvar i=0;i<5;i=i+1) begin : key'))
    suffix=cone[at:]
    assert tag[:at]==cone[:at] and tag.endswith(suffix)
    extra=tag[at:-len(suffix)].strip().splitlines()
    assert len(extra)==6
    head=['module verify(input [63:0] IN_predHistory, IN_writeHistory,',
          'input [84:0] native_pred, native_write, output bad);',
          'localparam integer tc_window=3;']
    head+=['reg [84:0] core_pred, core_write, static_pred, static_write;',
           'always @* begin','  core_pred=native_pred; core_write=native_write;',
           '  static_pred=native_pred; static_write=native_write;']
    def change(s,who,i):
        x=re.fullmatch(r'(pred|write)(Tags|Hashes)\[(i|\d)\]\[(\d)\] \^= (.+);',s.strip())
        assert x and x[3] in ('i',str(i)),s
        pos=int(i)*17+int(x[4])+(8 if x[2]=='Tags' else 0)
        lhs=f'{who}_{x[1]}[{pos}]'
        return f'  {lhs}={lhs} ^ ({x[5]});'
    for j,(i,body) in enumerate(bodies):
        decls=body.splitlines()
        assert len(decls)==5
        for line in decls[:3]:
            d=re.fullmatch(r'\s*automatic logic (eq|prev|delta)=(.+);',line)
            assert d
            head.insert(3,f'wire {d[1]}_{j}={d[2]};')
        for line in decls[3:]:
            head.append(change(re.sub(r'\b(eq|prev|delta)\b',r'\1_'+str(j),line),'core',i))
        head.append(change(extra[j],'static',i))
    head+=['end','assign bad=(core_pred!=static_pred)||(core_write!=static_write);','endmodule']
    Path('ports.sv').write_text('\n'.join(head)+'\n')
    with open('ports.log','w') as out:
        subprocess.run([os.getenv('YOSYS','yowasp-yosys'),'-Q','-p',
            'read_verilog -sv ports.sv; prep -top verify -flatten; opt -full; check -assert; sat -verify -prove bad 0 -show-inputs'],
            stdout=out,stderr=subprocess.STDOUT,check=True)
    assert Path('ports.log').read_text().count('SAT proof finished - no model found: SUCCESS!')==1
    print('PASS mode 3 vs both static key updates at arbitrary 128 history and 170 native key bits')

if __name__=='__main__': generate()
