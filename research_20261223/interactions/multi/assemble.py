"""Emit two AArch64 tests whose true dependence graph is identical."""
from pathlib import Path
here=Path(__file__).resolve().parent
def block(fresh):
    for a in range(0,8,2):
        for odd in [0,1]:
            yield f'trn{odd+1} v{a+odd}.8h, v{16+a}.8h, v{17+a}.8h'
    for a in range(0,8,2):
        yield f'add v{a+16}.8h, v{a}.8h, v{a+1}.8h'
        yield f'sub v{a+17}.8h, v{a}.8h, v{a+1}.8h'
    for a in [0,1,4,5]:
        for odd in [0,1]:
            yield f'trn{odd+1} v{a+2*odd}.4s, v{16+a}.4s, v{18+a}.4s'
    base=24 if fresh else 0
    for i in range(8):yield f'abs v{base+i}.8h, v{i}.8h'
    for i,j in enumerate([0,1,4,5]):yield f'umax v{i}.8h, v{base+j}.8h, v{base+j+2}.8h'
    for i in range(4):yield f'add v{16+i}.8h, v{i}.8h, v{20+i}.8h'
    for i,seed in enumerate([137,73,53,221]):yield f'movi v{4+i}.8h, #{seed}'
    for i in range(4):yield f'eor v{20+i}.16b, v{16+i}.16b, v{4+i}.16b'
def rows(fresh):
    name='fresh' if fresh else 'inplace'
    yield '.p2align 12'
    yield '.globl _neon_'+name
    yield '_neon_'+name+':'
    for i in range(8):yield f'ldr q{16+i}, [x0, #{i*16}]'
    yield f'Lloop_{name}:'
    for _ in range(4):yield from block(fresh)
    yield 'sub x2, x2, #1'
    yield f'cbnz x2, Lloop_{name}'
    for i,q in enumerate([0,1,2,3,16,17,18,19,20,21,22,23]):yield f'str q{q}, [x1, #{i*16}]'
    yield 'ret'
if __name__=='__main__':
    with (here/'.tmp/kernel.S').open('w') as out:
        print('.text',file=out)
        for fresh in [False,True]:
            for line in rows(fresh):print(line,file=out)
