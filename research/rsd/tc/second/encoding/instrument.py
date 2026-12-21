"""Compare the run-time switch's real tc_view() against all three static circuits."""
from pathlib import Path
import subprocess,sys,shutil
folder=Path(__file__).resolve().parents[1]/'fold'
source=Path(sys.argv[1])/'src/TagePredictor.sv'
path=Path('instrument/src/TagePredictor.sv')
path.parent.mkdir(exist_ok=True,parents=True)
shutil.copyfile(source,path)
subprocess.run([sys.executable,'-B',str(folder/'patch.py'),'instrument'],check=True)
s=path.read_text()
for sig,tap in [('IN_predHistory','tc_pred_view'),('IN_writeHistory','tc_write_view')]:
    assert s.count(f'assign {tap}[g] = (g==3) ? tc_view({sig},tc_mode) : {sig};')==1
    assert s.count(f'{tap}[i][')==3
def func(source,name):
    i=source.index(name)
    return source[i:source.index('endfunction',i)+len('endfunction')]
code=['module instrument(input wire [63:0] h,output wire bad);',
      func(s,'function automatic logic [63:0] tc_view')]
checks=['tc_view(h,0)!=h']
for i,name in enumerate(['stride','code','shuffled'],1):
    rtl=Path('fold_'+name+'.sv').read_text()
    code.append(func(rtl,'function automatic logic [31:0] tc_fold').replace('tc_fold','map_'+name))
    checks.append(f'tc_view(h,{i})!={{h[63:32],map_{name}(h)}}')
code.extend(['assign bad='+' || '.join(checks)+';','endmodule'])
Path('instrument.sv').write_text('\n'.join(code)+'\n')
