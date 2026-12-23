"""Produce small local x86-64 v2-like records with separate held-out operand labels."""
import pathlib,sys,struct,collections,random,hashlib
from capstone import Cs,CS_ARCH_X86,CS_MODE_64,CS_GRP_JUMP,CS_GRP_CALL,CS_GRP_RET
from capstone.x86 import X86_OP_MEM,X86_OP_REG,X86_OP_IMM
from unicorn import Uc,UC_ARCH_X86,UC_MODE_64,UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_MEM_WRITE
from unicorn import x86_const as reg
from elftools.elf.elffile import ELFFile
import zstandard
P=pathlib.Path(sys.argv[1])
fused=len(sys.argv)>2 and sys.argv[2]=='fuse'
edge=len(sys.argv)>2 and sys.argv[2]=='edge'
collide=len(sys.argv)>2 and sys.argv[2]=='collision'
CODE=0x100000
DATA=0x400000
STACK=0x800000
STOP=CODE+0xF0000
SIZE=0x100000
MASK=(1<<64)-1
canon={}
full={}
for i,group in enumerate(('rdi edi di dil','rsi esi si sil','rbp ebp bp bpl','rsp esp sp spl','rbx ebx bx bl bh','rdx edx dx dl dh','rcx ecx cx cl ch','rax eax ax al ah',*(f'r{j} r{j}d r{j}w r{j}b' for j in range(8,16))),3):
    for name in group.split():canon[name]=i
    full[i]=getattr(reg,'UC_X86_REG_'+group.split()[0].upper())
canon.update({'eflags':25,'rflags':25,'rip':26,'eip':26})
def ids(op,regs):
    return list(dict.fromkeys(canon[op.reg_name(x)] for x in regs))
class Decoded:
    def __init__(self,op):
        self.pc=op.address;self.size=op.size;self.mnem=op.mnemonic
        self.output=ids(op,op.regs_access()[1]);self.input=[] if op.mnemonic=="nop" else ids(op,op.regs_access()[0])
        self.explicit=None
        operands=[m for m in op.operands if m.type==X86_OP_MEM and op.mnemonic!='nop']
        if len(operands)==1:
            mem=operands[0].mem
            terms=[]
            if mem.base:terms.append((canon[op.reg_name(mem.base)],1))
            if mem.index:terms.append((canon[op.reg_name(mem.index)],mem.scale))
            gprs=[k for k in self.input if k in full]
            if not mem.segment and all(k in gprs for k,s in terms):
                mask=sum(1<<j for j,k in enumerate(gprs) if any(k==a for a,s in terms))
                self.explicit=([(full[k],s) for k,s in terms],mem.disp,(1<<(8*op.addr_size))-1,mask)
        self.b=7
        if op.group(CS_GRP_JUMP):self.b=0 if op.mnemonic=='jmp' else 2
        if op.group(CS_GRP_CALL):self.b=3 if op.operands[0].type==X86_OP_IMM else 4
        if op.group(CS_GRP_RET):self.b=5
        self.swap=op.mnemonic=='movbe'
        self.mov=op.mnemonic in ('mov','movbe') and op.operands[0].type==X86_OP_MEM
        self.site=[]
        if self.mov:
            mem,val=op.operands
            terms=[]
            assert not mem.mem.segment
            self.disp=mem.mem.disp
            if mem.mem.base:terms.append((canon[op.reg_name(mem.mem.base)],1))
            if mem.mem.index:terms.append((canon[op.reg_name(mem.mem.index)],mem.mem.scale))
            assert all(k!=26 for k,_ in terms)
            assert val.type in (X86_OP_REG,X86_OP_IMM)
            self.width=mem.size;self.mask=(1<<(8*mem.size))-1
            assert val.size==mem.size
            self.datum=val.type==X86_OP_REG
            self.immediate=val.imm if not self.datum else 0
            self.source=getattr(reg,'UC_X86_REG_'+op.reg_name(val.reg).upper()) if self.datum else None
            self.addr=[(full[k],s) for k,s in terms]
            raw=[(k,s,False) for k,s in terms]
            if self.datum:raw.append((canon[op.reg_name(val.reg)],0,True))
            assert set(k for k,*_ in raw)==set(self.input) and not self.output,(self.mnem,self.input,self.output,raw)
            for mode in range(3):
                if mode==2:roles=raw[:]
                else:
                    merged={}
                    for k,s,d in raw:
                        a,b=merged.get(k,(0,False));merged[k]=(a+s,b or d)
                    roles=[(k,s,d) for k,(s,d) in merged.items()]
                if mode and roles:
                    pos=((self.pc*0x9e3779b97f4a7c15)&MASK)>>32
                    pos%=len(roles);roles=roles[pos:]+roles[:pos]
                regs=[k for k,s,d in roles];scale=[s for k,s,d in roles]+[0]*(3-len(roles))
                data=next((j for j,(_,_,d) in enumerate(roles) if d),3)
                duplicate=len(set(regs))!=len(regs)
                self.site.append((regs,(self.width,len(regs),data,*scale,int(duplicate),self.mask)))
        assert len(self.output)<=2 and len(self.input)<=4,(self.mnem,self.input,self.output)
with (P/('fused.o' if fused else 'edge.o' if edge else 'collision.o' if collide else 'kernels.o')).open('rb') as f:
    elf=ELFFile(f);section=elf.get_section_by_name('.text')
    assert not elf.get_section_by_name('.rela.text')
    code=section.data()
    entry={s.name:CODE+int(s['st_value']) for s in elf.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type']=='STT_FUNC'}
decoder=Cs(CS_ARCH_X86,CS_MODE_64);decoder.detail=True
class Capture:
    def __init__(self,name,n):
        self.name=name;self.n=n
        self.cache={};self.loadtruth={}
        self.writes=self.reads=self.steps=self.moved=0
        self.current=None;self.latest=collections.Counter()
        self.destinations=[]
        for j in range(3):
           target=P/f'{name}.{j}.zst'
           self.destinations.append(zstandard.ZstdCompressor(level=1).stream_writer(target.open('wb')))
        self.user=Uc(UC_ARCH_X86,UC_MODE_64);u=self.user
        for address in (CODE,DATA,STACK):u.mem_map(address,SIZE)
        u.mem_write(CODE,code);self.data=random.Random(103).randbytes(SIZE);u.mem_write(DATA,self.data)
        u.mem_write(STACK+SIZE-8,struct.pack('<Q',STOP))
        u.reg_write(reg.UC_X86_REG_RIP,entry[name]);u.reg_write(reg.UC_X86_REG_RSP,STACK+SIZE-8)
        u.reg_write(full[3],DATA);u.reg_write(full[4],n)
        u.hook_add(UC_HOOK_CODE,self.instruction)
        u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,self.memory)
        u.emu_start(entry[name],STOP,count=3000000)
        assert u.reg_read(reg.UC_X86_REG_RIP)==STOP
        self.flush(STOP)
        for d in self.destinations:d.close()
        if name=='merge':
           truth=sorted(struct.unpack_from(f'<{n}I',self.data))
           actual=list(struct.unpack(f'<{n}I',u.mem_read(DATA if n.bit_length()%2 else DATA+8192*4,n*4)))
           assert actual==truth
        if name=='heapsort':
           truth=sorted(struct.unpack_from(f'<{n*6}I',self.data)[1::6])
           assert list(struct.unpack(f'<{n*6}I',u.mem_read(DATA,n*24))[1::6])==truth
        for j in range(3):
           with (P/f'{name}.{j}.truth').open('w') as out:
              print(self.steps,len(self.latest),file=out)
              for pc,k in sorted(self.latest.items()):print(pc,k,*self.cache[pc].site[j][1],*( [int(self.cache[pc].swap)] if edge else [] ),file=out)
        with (P/f'{name}.fuse').open('w') as out:
            print(self.steps,len(self.loadtruth),file=out)
            for pc,k in sorted(self.loadtruth.items()):print(pc,k,file=out)
        print(name,n,self.steps,self.reads,self.writes,self.moved,len(self.latest),hashlib.sha256(u.mem_read(DATA,SIZE)).hexdigest(),sep=',',flush=True)
    def flush(self,next_pc):
        obj=self.current
        if obj is None:return
        record=self.record
        if obj.b!=7:record[9]=int(next_pc!=obj.pc+obj.size)
        if record[116]:
           address=struct.unpack_from('<Q',record,16)[0];width=record[116]
           actual=self.user.mem_read(address,width)
           if obj.mov:assert actual==self.expected,(obj.pc,actual,self.expected)
           record[384:384+width]=actual
        if obj.mov:
           assert record[116]==obj.width and not record[112]
           self.latest[obj.pc]+=1
           for j,d in enumerate(self.destinations):
              regs=obj.site[j][0];record[12:16]=bytes(regs+[0]*(4-len(regs)));d.write(record)
        else:
           for d in self.destinations:d.write(record)
    def instruction(self,u,pc,size,_):
        self.flush(pc);self.steps+=1
        if pc not in self.cache:self.cache[pc]=Decoded(next(decoder.disasm(bytes(u.mem_read(pc,size)),pc)))
        op=self.current=self.cache[pc]
        assert size==op.size
        out=self.record=bytearray(512)
        struct.pack_into('<Q',out,0,pc);out[8]=int(op.b!=7);out[120]=op.b;out[121]=3
        out[10:10+len(op.output)]=bytes(op.output);out[12:12+len(op.input)]=bytes(op.input)
    def memory(self,u,kind,addr,width,value,_):
        op=self.current;out=self.record
        assert 0<width<=8
        if kind==UC_MEM_WRITE:
            self.writes+=1;slot=4;offset=16
            datum=value&((1<<(8*width))-1)
            if op.mov:
                expected=(op.disp+sum(u.reg_read(k)*factor for k,factor in op.addr))&MASK
                assert addr==expected and width==op.width,(op.pc,addr,expected,width)
                payload=(u.reg_read(op.source) if op.datum else op.immediate)&op.mask
                if op.swap:payload=int.from_bytes(payload.to_bytes(width,"little"),"big")
                self.expected=payload.to_bytes(width,"little")
                if not op.swap:assert datum==payload,(op.pc,datum,payload)
                self.moved+=1
            payload=datum.to_bytes(width,'little')
        else:
            self.reads+=1;slot=0;offset=32
            payload=u.mem_read(addr,width)
            if op.explicit is not None:
                terms,disp,mask,roles=op.explicit
                expected=(disp+sum(u.reg_read(k)*factor for k,factor in terms))&mask
                assert expected==addr,(op.pc,op.mnem,expected,addr)
                self.loadtruth[op.pc]=roles
        assert not out[112+slot],(op.pc,op.mnem,slot)
        struct.pack_into('<Q',out,offset,addr);out[112+slot]=width
        out[128+slot*64:128+slot*64+width]=payload
print('kernel,n,steps,reads,writes,movstores,sites,final_sha256')
for name,n in ([('fused',512)] if fused else [('scatter_read',2048),('delayed',2048),('delayed_split',2048),('scatter_split',2048)] if collide else [('repeated',512),('byteorder',512),('byteorder_single',512)] if edge else [('shapes',512),('heapsort',256),('scatter',1024),('merge',512),('packed',1024)]):
    Capture(name,n)
