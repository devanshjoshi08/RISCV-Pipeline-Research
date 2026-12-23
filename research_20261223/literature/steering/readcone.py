"""Bounded combinational prestate recovery cones. No sequential predictor or pipe."""
from pathlib import Path
from phr import *
from nets import ring_cost
import subprocess,collections,json,math,os,shutil
ROOT=Path(__file__).resolve().parent
D=ROOT.parent/'.work/steering'
YOSYS=os.environ.get('YOSYS',str(D/'synth/bin/yowasp-yosys'))
def cat(terms):
    return '{'+', '.join(reversed(list(terms)))+'}'
def xor(parts):
    if len(parts)==1:return parts[0]
    k=1<<((len(parts)-1).bit_length()-1)
    return '('+xor(parts[:k])+' ^ '+xor(parts[k:])+')'
def rol(name,w,d):
    j=d%w
    if j==0:return name
    return f'{{{name}[{w-j-1}:0], {name}[{w-1}:{w-j}]}}'
def choose(addr,data,w):
    n=len(data);depth=(n-1).bit_length()
    q=data+[(f"{w}'bx") for _ in range((1<<depth)-n)]
    for i in range(depth):
        q=[f'({addr}[{i}] ? {q[u+1]} : {q[u]})' for u in range(0,len(q),2)]
    return q[0]
def foldbit(x,n,w):
    return cat(xor([f'{x}[{j}]' for j in range(i,n,w)]) for i in range(w))
class Design:
    def __init__(self,mode):
        self.mode=mode
        self.raw=mode in ('raw','relative','aligned')
        self.bank=mode.startswith('bank')
        self.pack=mode.startswith('pack')
        self.ext=mode.endswith('2')
        self.limit=H if self.raw else 109 if self.ext else 56
        self.off=sorted((set(range(25)) if mode=='aligned' else S|({4,5} if self.ext else set())))
        self.long=[(h,w) for h,w in PAIRS if h>self.limit]
        self.lens=sorted(set(h for h,w in self.long))
        self.anc=sum(w for h,w in self.long)
        self.width=self.anc+((self.limit-A)+14+16*len(self.lens) if self.pack else 0)
        self.ringbits=0 if self.pack else P if mode in ('raw','relative') else N*16
        self.bits=self.ringbits+self.width*R
        self.nptr=266 if mode=='raw' else 67 if mode=='relative' else 272
        self.code=[]
    def wire(self,width,name,value):
        self.code.append(f'wire [{width-1}:0] {name} = {value};')
        return name
    def rotate(self,source,n,unit,control,order):
        for i in reversed(order):
            source=self.wire(n,source+'r',f'{control}[{i}] ? {rol(source,n,-unit*(1<<i))} : {source}')
        return source
    def generate(self):
        self.code=['module cone(input wire [8:0] p, input wire [12:0] low, input wire ['+str(self.bits-1)+':0] data, output wire [341:0] out);']
        wi=self.wire
        mode=self.mode
        tags={}
        if mode in ('raw','relative'):
            if mode=='raw':
                order=ring_cost(P,range(384),2)[2]
                raw=self.rotate('data',P,2,'p',order)
            else:
                raw=wi(384,'rels','data >> {p[6:0],1\'b0}')
            wi(H,'hist','{'+raw+'[383:0],low}')
        else:
            wi(6,'g','p[8:3]');wi(3,'d','p[2:0]')
            if self.width:
                wi(4,'ac',"g>=6'd24 ? g-6'd24 : g>=6'd12 ? g-6'd12 : g")
                w=self.width
                wi(w,'arow',choose('ac',[f'data[{self.ringbits+i*w} +: {w}]' for i in range(R)],w))
                cursor=0
                for n,w in self.long:
                    tags[n,w]=wi(w,f'anch{n}_{w}',f'arow[{cursor} +: {w}]')
                    cursor+=w
                assert cursor==self.anc
            if self.pack:
                wi(self.limit-A+14,'shortraw',f'arow[{self.anc} +: {self.limit-A+14}]')
                wi(14,'added','shortraw[13:0]')
                for j,n in enumerate(self.lens):
                    wi(16,f'gone{n}',f'arow[{self.anc+self.limit-A+14+16*j} +: 16]')
            else:
                if self.bank:
                    wi(1,'upper',"g >= 6'd17")
                    wi(5,'lo',"upper ? (g-6'd17) : g")
                    banks=[]
                    for i in range(17):
                        # Bank i holds physical words i and i+17. Offset 24 flips the normal choice.
                        ext=(i+7)%17
                        sel=f"(upper ^ (lo < 5'd{i}) ^ (lo == 5'd{ext}))"
                        banks.append(f'({sel} ? data[{(i+17)*16} +: 16] : data[{i*16} +: 16])')
                    wi(272,'r0',cat(banks))
                    order=ring_cost(17,[-e for e in self.off])[2]
                    r=self.rotate('r0',272,16,'lo',order);m=17
                else:
                    wi(544,'r0','data[543:0]')
                    order=ring_cost(34,[-e for e in self.off])[2]
                    r=self.rotate('r0',544,16,'g',order);m=34
                wi(400,'frm',cat((f'{r}[{(-e%m)*16} +: 16]' if e in self.off else "16'b0") for e in range(25)))
                wi(self.limit-A+14,'shortraw',f'frm[2 +: {self.limit-A+14}]')
                if self.lens:wi(14,'added','shortraw[13:0]')
                for n in self.lens:wi(16,f'gone{n}',f'frm[{n-A} +: 16]')
            wi(4,'shift',"{~d,1'b0}")
            wi(self.limit-A,'shortbits','shortraw >> shift')
            wi(self.limit,'hist','{shortbits,low}')
            for n in self.lens:
                wi(2,f'tap{n}',f'gone{n} >> shift')
            if self.lens:
                wi(14,'ma',cat((f"(d > 3'd{i} ? added[{12-2*i} +: 2] : 2'd0)") for i in range(7)))
                for n in self.lens:
                    wi(14,f'mo{n}',cat((f"(d > 3'd{i} ? gone{n}[{14-2*i} +: 2] : 2'd0)") for i in range(7)))
        items=[]
        for n,w in PAIRS:
            if n<=self.limit:
                items.append(foldbit('hist',n,w));continue
            outputs=[]
            for bit in range(w):
                terms=[tags[n,w]+f'[{bit}]']
                for i in range(7):
                    for u in range(2):
                        target=-2*(i+1)+u
                        if target%w==bit:terms.append(f'ma[{2*i+u}]')
                        if (target+n-A)%w==bit:terms.append(f'mo{n}[{2*i+u}]')
                outputs.append(xor(terms))
            x=wi(w,f'z{n}_{w}',cat(outputs))
            for i in range(3):
                x=wi(w,x+'r',f'd[{i}] ? {rol(x,w,2<<i)} : {x}')
            items.append('('+rol(x,w,A)+' ^ '+foldbit('low',A,w)+')')
        for m in AGES:items.append(f'hist[{m+A-2} +: 2]' if m+A<=self.limit else f'tap{m+A}')
        self.code+=['assign out = '+cat(items)+';','endmodule']
        return '\n'.join(self.code)+'\n'
    def vectors(self):
        rng=random.Random(768)
        for rep in range(2):
            for p in range(self.nptr):
                low=rng.randrange(1<<13)
                if self.mode in ('raw','relative'):
                    data=rng.getrandbits(P)
                    stable=((data|(data<<P))>>(2*p))&((1<<384)-1)
                else:
                    g,d=divmod(p,8)
                    ring=rng.getrandbits(544)
                    frame=sum(((ring>>(((g-i)%34)*16))&65535)<<(16*i) for i in range(25))
                    old=frame>>16
                    stable=(frame>>(16-2*d))&((1<<384)-1)
                    data=ring if self.ringbits else 0
                    row=0;pos=0
                    for h,w in self.long:
                        row|=f(old&((1<<(h-A))-1),w)<<pos
                        pos+=w
                    if self.pack:
                        bits=self.limit-A+14
                        row|=((frame>>2)&((1<<bits)-1))<<pos;pos+=bits
                        for h in self.lens:
                            row|=((frame>>(h-A))&65535)<<pos;pos+=16
                    assert pos==self.width
                    for i in range(R):
                        data|=(row if i==anchor(g) else rng.getrandbits(pos))<<(self.ringbits+i*pos)
                hist=(stable<<13)|low
                answer=0;pos=0
                for value,(_,w) in zip(exact(hist),PAIRS):
                    answer|=value<<pos;pos+=w
                for m in AGES:
                    answer|=((stable>>(m-2))&3)<<pos;pos+=2
                assert pos==342
                yield '%x %x %x %x\n'%(p,low,data,answer)
    def verify(self):
        dir=D/self.mode
        dir.mkdir(exist_ok=True,parents=True)
        (dir/'cone.v').write_text(self.generate())
        (dir/'vectors.dat').write_text(''.join(self.vectors()))
        tb=f'''module tb;
reg [8:0] p; reg [12:0] low; reg [{self.bits-1}:0] data;
wire [341:0] out; reg [341:0] expected;
cone dut(p,low,data,out);
integer f,n=0;
initial begin
 f=$fopen("vectors.dat","r");
 while($fscanf(f,"%x %x %x %x",p,low,data,expected)==4) begin
    #1;
    if (out !== expected) $fatal(1,"Mismatch p=%d, out=%h expected=%h",p,out,expected);
    n=n+1;
 end
 if(n!={2*self.nptr}) $fatal(1,"bad vector count");
end
endmodule
'''
        (dir/'tb.v').write_text(tb)
        subprocess.run(['iverilog','-g2012','-o','run','cone.v','tb.v'],cwd=dir,check=True)
        subprocess.run(['vvp','run'],cwd=dir,check=True)
        return dir
    def run(self):
        d=self.verify()
        if os.getenv('CHECK_ONLY'):return [self.mode,2*self.nptr]
        command='read_verilog -sv cone.v; hierarchy -top cone; proc; opt; techmap; opt; write_json cells.json; abc -lut 6; clean; write_json lut.json'
        with (d/'yosys.log').open('w') as log:
            subprocess.run(['nice','-n','15',YOSYS,'-p',command],cwd=d,check=True,stdout=log,stderr=subprocess.STDOUT)
        a=counts(d/'cells.json');b=counts(d/'lut.json')
        return [self.mode,2*self.nptr,self.bits,a[0],a[1],a[2]['$_MUX_'],a[2]['$_XOR_'],b[0],b[1],a[3],b[3]]
def counts(path):
    module=json.loads(path.read_text())['modules']['cone']
    cells=module['cells']
    by=collections.Counter(c['type'] for c in cells.values())
    src={};fans=collections.Counter()
    for c in cells.values():
        inp=tuple(v for key,vals in c['connections'].items() if c['port_directions'][key]=='input' for v in vals)
        fans.update(v for v in inp if type(v)==int)
        for key,vals in c['connections'].items():
            if c['port_directions'][key]=='output':
                for v in vals:src[v]=inp
    @lru_cache(None)
    def depth(v):
        return 0 if v not in src else 1+max(map(depth,src[v]))
    return len(cells),max(map(depth,module['ports']['out']['bits'])),by,max(fans.values())
if __name__=='__main__':
    out=csv.writer(sys.stdout,lineterminator='\n')
    if not os.getenv('CHECK_ONLY'):out.writerow('mode vectors data_bits primitives depth mux xor lut6 lut_depth max_fanout lut_max_fanout'.split())
    for mode in sys.argv[1:] or ['raw','relative','aligned','bank0','bank2','wide0','wide2','pack0']:
        out.writerow(Design(mode).run());sys.stdout.flush()
