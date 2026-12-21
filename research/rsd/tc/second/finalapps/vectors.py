"""Deterministic input bytes and numeric oracles. No simulator dependencies."""
import itertools
import math
import json
import sqlite3

SIZES=dict(fannkuch=7,sieve=8192,sqlend=256,fix16=1024,tlsf=512,fastlz=8192,optparse=96,rectpack=160)

def arr(name,values,kind='unsigned char'):
    return 'static const '+kind+' '+name+'[]={'+','.join(map(str,values))+'};\n'

def flips(seq):
    n=0
    while seq[0]>1:
        k=seq[0]
        seq=seq[:k][::-1]+seq[k:]
        n+=1
    return n

def fannkuch(n):
    high=max(flips(v) for v in itertools.permutations(range(1,n+1)))
    return f'#define EXPECTED {high}\n'

def sieve(n):
    count=sum(all(x%d for d in range(2,math.isqrt(x)+1)) for x in range(2,n+1))
    return f'#define EXPECTED {count}\n'

def sqlend(n):
    sql=[]
    for i in range(n):
        table=f'items{i}'
        trig=f'CrEaTe TEMP TRIGGER tr{i} BEFORE INSERT ON {table} BEGIN UPDATE totals SET n=n+1;'
        sql.append((
            f"select '{i};literal', \"x;y\" from {table};",
            f"INSERT INTO {table} VALUES({i}, 'item {i}')",
            f"/* ; {i} */ UPDATE {table} SET price=:price WHERE code=@id;",
            f"DELETE FROM [{table}] WHERE x='open; {i}",
            trig+' END;',trig,trig+' END',
            f'-- query {i}\nSELECT * FROM `{table}` WHERE amount > {i};',
            f'select max(v) from {table}; /* unfinished {i}',
            f"select {i}; select {i+1} /* EOF */",
            f"explain select sum(x) from [{table}];",
            f"select {i} -- terminator hidden ;\n",
        )[i%12])
    expected=[int(i%12 in (0,2,4,7,10)) for i in range(n)]
    assert expected==[int(sqlite3.complete_statement(s)) for s in sql]
    return arr('queries',map(json.dumps,sql),'char *const')+arr('expected',expected)

def fix16(n):
    def rounded(x,y):
        return (1 if x*y>=0 else -1)*((abs(x)+abs(y)//2)//abs(y))
    values=[]; expected=[]
    for i in range(n):
        a=(i*38873+i*i*7919)%12000001-6000000
        b=5000+((i*97189+i*i*59)%5600000)
        if i%6==0: b=(b//4096)*4096
        if i%3==1: b=-b
        values.extend((a,b))
        expected.extend((rounded(a*b,65536),rounded(a*65536,b)))
    assert max(map(abs,expected))<2**31
    return arr('samples',values,'int32_t')+arr('expected',expected,'int32_t')

def tlsf(n):
    return arr('slots',((i*13+i*i//23)%24 for i in range(n)))+arr('lengths',
           (4*(4+(i*23+i*i//17)%45) for i in range(n)))

def fastlz(n):
    parts=[]
    for i in range(n//32+1):
        parts.extend((f'time={i:05d},sensor={i%13},state={i%4}; '.encode(),
                      bytes([i%5])*(i%23),
                      bytes((i*167+j*41+i*j)%256 for j in range((i*43)%37))))
    return arr('source',b''.join(parts)[:n])

def optparse(n):
    lines=[]; values=[]
    for i in range(n):
        file=f'file{i}'
        num=str(10+i)
        parts=(['--quiet','-v'],['-vq'],['--verbose','--quiet'],['-qv'])[i%4]
        dest=(['--output='+num],['-o',num],['--output',num],['-o'+num])[i//2%4]
        argv=['tool',file,*parts,*dest,'end']
        lines.append('{'+','.join(map(json.dumps,argv)) + ',NULL}')
        values.extend(('qv' if i%4 in (0,3) else 'vq').encode()+b'o'+num.encode()+b'\0'+file.encode()+b'\0end\0')
    return 'static char *const argv_list[COUNT][9]={'+','.join(lines)+'};\n'+arr('expected',values)

def rectpack(n):
    # Python skyline as individual column heights, with every boundary checked.
    rects=sorted(((4+(i*43+i*i//11)%31,3+(i*31+i*i//19)%25) for i in range(n)),
                 key=lambda r:(-r[1],-r[0]))
    heights=[0]*256
    result=[]
    for w,h in rects:
        y,x=min((max(heights[k:k+w]),k) for k in range(257-w))
        assert y+h<=512
        heights[x:x+w]=[y+h]*w
        result.extend((x,y))
    return arr('dimensions',itertools.chain.from_iterable(rects))+arr('expected',result,'int')

def generate(name,d):
    n=(7 if d==1 else 6) if name=='fannkuch' else SIZES[name]//d
    return f'#define COUNT {n}\n'+globals()[name](n)
