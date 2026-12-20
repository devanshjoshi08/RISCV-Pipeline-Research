"""Build A/B input pairs with an identical executable section and independent answers."""
from pathlib import Path
import shutil
import subprocess as sp
import sys
import traceback

sys.dont_write_bytecode = True
from prepare import Batch, PROGRAMS, digest, write_csv


def distance(a, b):
    prev = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1]+1, prev[j]+1, prev[j-1]+(x != y)))
        prev = row
    return prev[-1]


def values(xs):
    return '{'+','.join(map(str, xs))+'}'


def dataset(name, side):
    """C globals, input setup, kernel call, predicate, fault destination."""
    if name == 'dijkstra':
        graph = [[0 if i == j else (47*i+23*j+11*i*j+5) % 91+1
                  if not side or (j-i) % 10 == 1 or (5*i+3*j)%7 == 0 else 9999
                  for j in range(10)] for i in range(10)]
        d = [r.copy() for r in graph]
        for k in range(10):
            for i in range(10):
                for j in range(10):
                    d[i][j] = min(d[i][j], d[i][k]+d[k][j])
        expected = [d[i][j] for j in range(10) for i in range(10)]
        return (f"""extern int AdjMatrix[10][10], output[100];
int matrix[10][10] = {values(map(values,graph))};
int answer[100] = {values(expected)};""",
                'memcpy(AdjMatrix,matrix,sizeof matrix);', 'initialise_benchmark(); return benchmark();',
                '!memcmp(output,answer,sizeof answer)', 'output')
    if name == 'levenshtein':
        words = (['abcdefghijkl', 'abcdxfghijkl', 'abcdxfghijkz', 'abbdefghijll', 'abcdffghikjl'],
                 ['abcdefghijkl', 'mnoapqbrstuv', 'whxoyqzkwloa', 'jfybsmeaouip', 'nsguhebrvayi'])[side]
        assert all(len(w)==12 for w in words)
        answer = sum(distance(x, y) for x in words for y in words)
        return (f"""extern const char *strings[5];
char word[5][13] = {values('"'+x+'"' for x in words)};
volatile int answer = {answer};""",
                'for(int i=0;i<5;i++) strings[i]=word[i];', 'return benchmark();',
                'result == answer', 'a0')
    if name == 'fdct':
        tile = ([160,96,96,160,160,96,96,160] if side else [128]*8)*8
        answer = [1024]+[0]*63
        if side:
            answer[4] = 256
        return (f"""extern void fdct(short *,int);
short tile[64] = {values(tile)}, transformed[64], answer[64] = {values(answer)};""",
                '', 'memcpy(transformed,tile,sizeof tile); fdct(transformed,8); return 0;',
                '!memcmp(transformed,answer,sizeof answer)', 'transformed')
    if name == 'aha-compress':
        words = [(0x547ae8a3*i+0x735ec041)&0xffffffff for i in range(32)]
        masks = [sum(1<<((i+j*11)%32) for j in range(4)) for i in range(32)]
        if side:
            masks = [0xffffffff ^ m for m in masks]
        expected = [sum(((x>>src)&1)<<dst for dst,src in
                        enumerate(j for j in range(32) if (m>>j)&1)) for x,m in zip(words,masks)]
        declarations = '\n'.join(f'extern unsigned compress{i}(unsigned,unsigned);' for i in range(1,5))
        return (f"""{declarations}
unsigned words[32] = {values(words)}, masks[32] = {values(masks)};
unsigned packed[4][32], answer[32] = {values(expected)};""", '',
                'for(int i=0;i<32;i++) {' + ''.join(
                   f'packed[{k-1}][i]=compress{k}(words[i],masks[i]);' for k in range(1,5))
                + '} return 0;',
                ' && '.join(f'!memcmp(packed[{k}],answer,sizeof answer)' for k in range(4)),
                'packed')
    if name == 'strstr':
        s = ('abbb'*32, 'abba'*32)[side]
        answer = 1+sum(s.startswith('abba', i) for i in range(1,len(s)))
        return (f"""extern char *text;
char hay[] = "{s}";
volatile int answer = {answer};""", 'text=hay;', 'return benchmark();', 'result == answer', 'a0')
    if name == 'tarai':
        a,b,c = [(9,5,3),(10,6,4)][side]
        answer = b if a<=b else c if b<=c else a
        return (f"""extern int x,y,z;
volatile int xyz[3]={values([a,b,c])}, answer={answer};""",
                'x=xyz[0]; y=xyz[1]; z=xyz[2];', 'return benchmark();', 'result == answer', 'a0')
    if name == 'cnt':
        numbers = [(-1 if i<50 else 1)*(3+37*i) for i in range(100)]
        if side:
            seed = 20261220
            for i in range(99,0,-1):
                seed = (1664525*seed+1013904223)&0xffffffff
                j = seed%(i+1)
                numbers[i], numbers[j] = numbers[j], numbers[i]
        return (f"""extern int Array[10][10], Postotal, Poscnt, Negcnt;
int numbers[100]={values(numbers)};
volatile int positive={sum(x for x in numbers if x>=0)}, negative={sum(x for x in numbers if x<0)};""",
                'memcpy(Array,numbers,sizeof numbers);', 'return benchmark();',
                'result == positive && Postotal == negative && Poscnt == 50 && Negcnt == 50', 'a0')
    raise ValueError(name)


class Pair(Batch):
    call = 'iteration'

    def driver(self, name, reps):
        globals_, setup, invoke, predicate, _ = dataset(name, self.side)
        return f"""#include "support.h"
#include <string.h>
void initialise_benchmark(void);
volatile unsigned repetitions={reps};
{globals_}
__attribute__((noinline)) int iteration(void) {{ {invoke} }}
__attribute__((noinline)) int benchmark_body(unsigned n) {{
    int result=0;
    while(n--) result=iteration();
    return result;
}}
int main(void) {{
    {setup}
    int result=benchmark_body(repetitions);
    return ({predicate}) ? 0x600d0001 : 0;
}}
"""


def text_section(batch,name):
    target = batch.work/(name+'.text')
    sp.run(['riscv64-elf-objcopy','-O','binary','-j','.text',batch.work/(name+'.elf'),target],check=True)
    return digest(target)


def pairs(proc, root):
    pair = [Pair(proc,root/directory) for directory in ('pair-a','pair-b')]
    for side, batch in enumerate(pair):
        batch.side = side
        if (root/'beebs.tgz').exists():
            shutil.copyfile(root/'beebs.tgz',batch.work/'beebs.tgz')
        batch.setup()
    attempts, completed = [], [[],[]]
    for name in PROGRAMS:
        record = dict(program=name, single_a='', single_b='', repetitions='', text_sha256='', status='FAIL', error='')
        try:
            symbol = dataset(name,0)[-1]
            for b,k in zip(pair,['single_a','single_b']):
                b.build(name,1)
                record[k] = b.simulate(name,1,symbol)[2]
            larger = max(record['single_a'],record['single_b'])
            reps = record['repetitions'] = max(1,(350000+larger//2)//larger)
            a, b = [x.checked(name,reps,symbol) for x in pair]
            digests = [text_section(x,name) for x in pair]
            assert digests[0] == digests[1], ('changed .text', digests)
            assert a[2]['sha256'] != b[2]['sha256']
            completed[0].append(a)
            completed[1].append(b)
            record.update(text_sha256=digests[0],status='PASS')
            print(name, a[2]['instructions'],b[2]['instructions'], 'PASS',flush=True)
        except Exception as exc:
            traceback.print_exc()
            record['error'] = repr(exc)
        attempts.append(record)
        write_csv(root/'pairs.csv',attempts)
    if completed[0]:
        for batch, rows in zip(pair, completed):
            for path, records in zip(['reference.csv','manifest.csv','branches.csv'], zip(*rows)):
                write_csv(batch.work/path,records)
    if len(completed[0]) != len(PROGRAMS):
        raise SystemExit('See pairs.csv for failures')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without Python -O')
    pairs(*(Path(x).resolve() for x in sys.argv[1:]))
