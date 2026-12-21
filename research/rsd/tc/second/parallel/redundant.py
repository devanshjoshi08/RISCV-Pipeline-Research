"""Add seven bits per saved and live word as a competing architecture."""
from pathlib import Path
import os,sys,subprocess,re
here=Path(__file__).resolve().parent
enc=here.parent/'encoding'
def run(name):subprocess.run([sys.executable,'-B',enc/name,'--redundant'],check=True)
source=(Path(sys.argv[1])/'cone.sv').read_text()
gold=(Path(sys.argv[1])/'reference.sv').read_text()
s=source.replace('input wire [63:0] history,saved','input wire [70:0] history,saved').replace('output wire [63:0] updated','output wire [70:0] updated')
a=s.index('wire [31:0] s0=')
b=s.index('assign updated = lookupHistory;')
new=s[a:b].replace('wire [31:0]', 'wire [38:0]').replace('tc_look(saved,','tc_redundant(saved[63:0],saved[70:64],').replace('tc_look(history,','tc_redundant(history[63:0],history[70:64],')
s=s[:a]+(here/'extra.svh').read_text()+new+s[b:]
s=s.replace('assign updated = lookupHistory;', 'assign updated = {short_read[38:32],lookupHistory};')
s=s.replace(',short_read}',',short_read[31:0]}').replace(',short_write}',',short_write[31:0]}')
s=s.replace('ctl[0] ? recovered : (advance ? advanced : history)','ctl[0] ? recovered : (advance ? advanced : history[63:0])')
s=s.replace('training ? earlier : saved;', 'training ? earlier : saved[63:0];')
for k in ['history','saved']:
    s=re.sub(r'(tc_(?:dual|step64)\()'+k+',',r'\1'+k+'[63:0],',s)
Path('cone.sv').write_text(s)
Path('reference.sv').write_text(gold)
run('map.py')
run('paths.py')
test="""module check(input [63:0] h,r, input [30:0] p,q,input [19:0] ctl,output bad);
"""+(enc/'project.svh').read_text()+"""
function automatic [6:0] age(input [63:0] w);
    reg [31:0] v;
    v=tc_project32(w);
    age=w[31:12]==w[19:0] ? w[30:24]^v[30:24] : 7'd127;
endfunction
wire [63:0] updated;
wire [70:0] other;
wire [84:0] a,b,c,d;
gold #(.MODE(2)) ref_design(h,r,p,q,ctl,updated,a,b);
DUT challenger({age(h),h},{age(r),r},p,q,ctl,other,c,d);
assign bad = ({age(updated),updated,a,b}!={other,c,d}) || age(64'd0)!=0;
endmodule
"""
Path('test.sv').write_text(test.replace('DUT','cone #(.MODE(2))'))
Path('gtest.sv').write_text(test.replace('DUT','mapped_extra'))
script='\n'.join('read_verilog -sv reference.sv '+s+'\nprep -top check -flatten\nopt -full\nsat -verify -prove bad 0\ndesign -reset' for s in ['cone.sv test.sv','cells.v extra.v gtest.sv'])
Path('equiv.ys').write_text(script+'\n')
with open('equiv.log','w') as f:subprocess.run([os.getenv('YOSYS','yowasp-yosys'),'-Q','-s','equiv.ys'],stdout=f,stderr=subprocess.STDOUT,check=True)
assert Path('equiv.log').read_text().count('SAT proof finished - no model found: SUCCESS!')==2
