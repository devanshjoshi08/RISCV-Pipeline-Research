"""Positive recovery and adversarially ambiguous observations on fully specified x86 dataflow."""
from challenge import *
from onehot import groups, aliases, solve, output
import random

def prepare():
    names={i:k for k,i in spec.items()}
    lines=['.intel_syntax noprefix','.text']
    def emit(title,init,body,counter='rcx'):
        lines.extend([f'.type {title}, @function',title+':',*init,f'mov {counter}, 12',f'.L{title}:',
                      *body,f'dec {counter}',f'jnz .L{title}',f'.size {title}, .-{title}'])
    for ident in aliases:
        root=names[key[ident]]
        counter,dest,tmp,extra=[r for r in ('rcx','rdx','rdi','r8','r9')if r!=root][:4]
        for levels in (0,2):
            base=extra if levels else root
            chain=[f'lea {tmp}, [{root}+16]',f'mov {extra}, {tmp}']if levels else []
            body=[f'xor {names[ident]}, 1',*chain,f'mov {dest}, [{base}+0x400000]']
            emit(f'a{levels}_{ident}',[f'mov {root}, 0'],body,counter)
    # BX write is a distractor. Both 16-bit writes are candidate aliases of RAX.
    # BX's entire value is recopied from an unchanged RDX, while AX changes each pass.
    emit('pair_seed',['mov rax, 0','mov rbx, 0','mov rdx, 0'],
         ['lea ax, [rcx]','lea bx, [rdx]','mov rdi, [rax+0x400000]'])
    emit('pair_swap',['mov rax, 0','mov rbx, 0','mov rdx, 0'],
         ['lea bx, [rcx]','lea ax, [rdx]','mov rdi, [rbx+0x400000]'])
    asm=W/'positive.s'
    asm.write_text('\n'.join(lines)+'\n')
    return build(asm)

def clauses(data,n):
    q=subprocess.run([W/'extract',str(n)],input=data,capture_output=True,check=True)
    return [dict(sink=k,depth=dep,count=int(c),links=terms.rstrip())for k,dep,c,l,r,pc,terms in csv.reader(q.stdout.decode().splitlines())]

def main():
    code,syms=prepare()
    print('seed,case,functions,events,clauses,forced,wrong,digest')
    for seed in (0,49,937):
        rename={}
        rng=random.Random(seed)
        for group in groups:
            perm=list(group)
            if seed:rng.shuffle(perm)
            rename.update(zip(group,perm))
        expected={rename[k]:key[k] for k in aliases}
        for tag in ('a0','a2','pair'):
            h=hashlib.sha256();rows=[];functions=0
            for name,offset,size in syms:
                if not name.startswith(tag):continue
                data,steps=run(code,offset,size,'complete',rename)
                h.update(data)
                relations=clauses(data,len(steps))
                assert len(relations)==1 and relations[0]['count']==11,(name,relations)
                if tag!='pair':assert int(relations[0]['depth'])==int(tag[-1])
                rows+=relations
                functions+=1
                if seed==0 and tag=='pair':
                    (W/(name+'.bin')).write_bytes(data)
                    with open(W/(name+'.csv'),'w') as f:
                        out=csv.writer(f,lineterminator='\n')
                        out.writerow('index pc mnemonic operands input output zf cf taken read_address'.split())
                        out.writerows(steps)
            sol=solve(rows,True)
            assert sol.items()<=expected.items()
            assert len(sol)==(52 if tag!='pair' else 0)
            print(seed,tag,functions,sum(r['count']for r in rows),len(rows),len(sol),sum(expected[k]!=v for k,v in sol.items()),h.hexdigest(),sep=',',flush=True)
if __name__=='__main__':main()
