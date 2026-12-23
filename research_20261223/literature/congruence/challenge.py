"""Assemble, emulate and check independently generated x86-64 effects."""
import csv, hashlib, itertools, pathlib, struct, subprocess, sys
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64, UC_HOOK_CODE, UC_HOOK_MEM_READ
from unicorn.x86_const import UC_X86_REG_EFLAGS
from capstone import Cs, CS_ARCH_X86, CS_MODE_64, CS_GRP_JUMP
from elftools.elf.elffile import ELFFile

D=pathlib.Path(__file__).resolve().parent
R=D.parents[1]
W=D.parent/'.work/congruence'
W.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(R/'congruence'))
from infer import infer,decode
BASE=0x101000
HEAP=0x400000
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(asm=D/'kernels.s'):
    source=R/'congruence/clauses.cc'
    assert digest(source)=='3dff583830abc71d8006b934f0008ceafe3e49334a8cc17f56403e7ab0a4cdb4'
    subprocess.run(['clang++','-std=c++20','-O2',source,'-o',W/'extract'],check=True)
    subprocess.run(['clang','-target','x86_64-unknown-linux-gnu','-c',asm,'-o',W/'kernels.o'],check=True)
    with open(W/'kernels.o','rb') as f:
        elf=ELFFile(f)
        assert elf.get_section_by_name('.rela.text') is None
        code=elf.get_section_by_name('.text').data()
        syms=[(s.name,s['st_value'],s['st_size'])for s in elf.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type']=='STT_FUNC']
    return code,syms

spec={r['name'].lower():int(r['id']) for r in csv.DictReader(open(R/'interactions/aliases/gpr.csv'))}
spec.update(rflags=25,eflags=25,rip=26,eip=26)
key={int(r['id']):int(r['parent']) for r in csv.DictReader(open(R/'interactions/aliases/gpr.csv'))}
dis=Cs(CS_ARCH_X86,CS_MODE_64)
dis.detail=True
def run(code,offset,size,mode,rename=None):
    emu=Uc(UC_ARCH_X86,UC_MODE_64)
    emu.mem_map(BASE,((len(code)+4095)//4096)*4096);emu.mem_map(HEAP,4096);emu.mem_write(BASE,code)
    steps=[]
    by_pc={op.address:op for op in dis.disasm(code[offset:offset+size],BASE+offset)}
    def log(m,pc,z,arg):
        op=by_pc[pc];assert op.size==z
        steps.append([op,m.reg_read(UC_X86_REG_EFLAGS),0])
    def mem(m,kind,addr,z,val,arg):
        assert not steps[-1][2] and z==8
        steps[-1][2]=addr
    emu.hook_add(UC_HOOK_CODE,log);emu.hook_add(UC_HOOK_MEM_READ,mem)
    end=BASE+offset+size
    emu.emu_start(BASE+offset,end,count=2048)
    assert len(steps)<2048
    data=bytearray();details=[]
    for j,(op,flags,addr) in enumerate(steps):
        reads,writes=([spec[op.reg_name(i)]for i in group] for group in op.regs_access())
        jump=op.group(CS_GRP_JUMP)
        if jump:
            reads.append(26);writes.append(26)
        if mode!='capstone':writes.sort(key=lambda x:x==25)
        if mode=='complete':
            if op.mnemonic=='bt':reads.append(25)
            if op.mnemonic=='bsf':reads.append(writes[0])
        if rename:
            reads=[rename.get(x,x) for x in reads]
            writes=[rename.get(x,x) for x in writes]
        nxt=steps[j+1][0].address if j+1<len(steps) else end
        taken=int(nxt!=op.address+op.size);assert not taken or jump
        assert len(reads)<=4 and len(writes)<=2
        data+=struct.pack('<Q8B6Q',op.address,int(jump),taken,*writes,*[0]*(2-len(writes)),*reads,*[0]*(4-len(reads)),0,0,addr,0,0,0)
        details.append((j,hex(op.address),op.mnemonic,op.op_str,' '.join(map(str,reads)),' '.join(map(str,writes)),flags>>6&1,flags&1,taken,hex(addr)))
    return data,details

def main():
    code,syms=build()
    print('case,mode,insns,addr_tests,addr_changes,flags_tests,flags_changes,witnesses,unsupported,clauses,backbone,input_sha')
    for name,offset,size in syms:
        for mode in ('capstone','dest_first','complete'):
            data,steps=run(code,offset,size,mode)
            r=subprocess.run([W/'extract',str(len(steps))],input=data,capture_output=True,check=True)
            stats=list(map(int,r.stderr.strip().split(b',')))
            assert len(stats)==14
            clauses=[]
            for sink,dep,count,l,r,pc,terms in csv.reader(r.stdout.decode().splitlines()):
                clauses.append(dict(atoms=decode(terms),depth=dep,count=int(count),site=pc))
            s,_,_=infer(clauses,True)
            bad=[r for r in clauses if not any(key[x]==key[y]for x,y in r['atoms'])]
            text=' '.join('d'+r['depth']+'-'+'+'.join(str(x)+'.'+str(y)for x,y in r['atoms']) for r in clauses)
            roots='UNSAT' if s is None else ' '.join(f'{x}={s[x]}' for x in sorted(s))
            print(name,mode,len(steps),stats[0],stats[1],stats[7],stats[8],sum(r['count'] for r in clauses),sum(r['count'] for r in bad),text,roots,hashlib.sha256(data).hexdigest(),sep=',',flush=True)
            with open(W/(name+'_'+mode+'.csv'),'w') as f:
                out=csv.writer(f,lineterminator='\n')
                out.writerow('index pc mnemonic operands input output zf cf taken read_address'.split())
                out.writerows(steps)
if __name__=='__main__':main()
