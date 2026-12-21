"""Offline fixture generation using exact integer arithmetic."""
import struct
from functools import reduce
from operator import xor

SIZES = dict(inih=120, nanoprintf=96, utf8=1800, heatshrink=1152,
             cobs=5120, minmea=64, cmp=560)


def array(name, values, kind='unsigned char'):
    return f'static const {kind} {name}[] = {{' + ','.join(map(str, values)) + '};\n'


def inih(n):
    lines, expected = [], bytearray()
    for i in range(n):
        if i % 9 == 0:
            section = f'node-{i // 9}'
            lines += ['', f'# group {i}', f'[{section}]']
        key = f'field{i}'
        val = (f'{i * 8017}', f'val {i}', 'true', 'off', 'local/test')[i % 5]
        lines.append(key + (' : ', '= ', '  =')[i % 3] + val + (' ; auto' if i % 4 == 0 else ''))
        for field in (section, key, val):
            expected += field.encode() + b'\0'
    return array('source', ('\n'.join(lines)+'\n\0').encode()) + array('expected', expected)


def nanoprintf(n):
    args = [(i * 27917 + i*i * 77999) % (1 << 32) for i in range(n)]
    out = ''
    for x in args:
        signed = (x & 0x7fffffff) - 0x40000000
        out += f'{x:08x} {signed:+11d} {x:d} {"rx" if x & 16 else "transmit":<9s}\n'
    return array('args', args, 'unsigned') + array('expected', out.encode()+b'\0')


def utf8(n):
    alphabet = 'abcdef中文हिन्दीЖäβε①🌐⛵🚲 0123456789\n'
    s = ''.join(alphabet[(i*17+i//83+i*i//127) % len(alphabet)] for i in range(n))
    data = s.encode()+b'\0'
    return array('source', data) + array('expected', map(ord, s), 'int32_t')


def heatshrink(n):
    out, bits = bytearray(), ''
    for i in range(n):
        if i < 13 or (i*41 + i*i//31) % 11 < 7:
            byte = (i*37 + i*i//17) % 256
            out.append(byte)
            bits += f'1{byte:08b}'
        else:
            dist = 1 + ((i*13 + i//5) % min(len(out),256))
            count = 2 + ((i*17+i//3) % 15)
            bits += f'0{dist-1:08b}{count-1:04b}'
            for _ in range(count):
                out.append(out[-dist])
    bits += '0' * (-len(bits) % 8)
    return array('source', int(bits, 2).to_bytes(len(bits)//8, 'big')) + array('expected', out)


def cobs(n):
    data = bytes((i*823+i//19) % 255 + 1 if i%1024 < 510 or (i*3+i*i//9)%13 > 1 else 0
                 for i in range(n))
    encoded = bytearray()
    for chunk in data.split(b'\0'):
        while len(chunk) >= 254:
            encoded.extend(b'\xff'+chunk[:254])
            chunk = chunk[254:]
        encoded.append(len(chunk)+1)
        encoded.extend(chunk)
    return array('source', data) + array('expected', encoded)


def minmea(n):
    sentences, exp = [], []
    for i in range(n):
        h,m,s = (i*7)%24, (i*13)%60, (i*47)%60
        a,b = 3751000+i*37, 14507000+i*89
        ns,ew,act = ('S' if i%5==1 else 'N'), ('E' if i%7<4 else 'W'), ('V' if i%11==3 else 'A')
        v,c = (i*73)%1000,(i*227)%3600
        day = 1+i%28
        raw = (f'GPRMC,{h:02}{m:02}{s:02},{act},{a//1000:04}.{a%1000:03},{ns},'
               f'{b//1000:05}.{b%1000:03},{ew},{v//10}.{v%10},{c//10}.{c%10},{day:02}0523,11.3,E')
        line = f'${raw}*{reduce(xor,raw.encode()):02X}\r\n'
        assert len(line) <= 82
        sentences += line.encode()+b'\0'
        exp += [h,m,s,int(act=='A'),a if ns=='N' else -a,b if ew=='E' else -b,v,c,day,5,23,113]
    return array('source', sentences) + array('expected', exp, 'int32_t')


def cmp(n):
    packet, exp = bytearray(b'\xdc'+struct.pack('>H',n)), []
    for i in range(n):
        # Each record is a one-pair map with a varying key and integer value.
        key = f'k{(i*17)%253}'
        packet.extend(bytes([0x81,0xa0+len(key)])+key.encode())
        val = (i%128, -1-i%32, 128+i%128, -33-i%90, 257+i*37, -131-i*11,
               65536+i*9347, -32770-i*73)[(i*11+i*i//41)%8]
        if -32 <= val < 128:
            packet.append(val & 255)
        else:
            for marker,fmt,lo,hi in [(204,'B',128,255),(208,'b',-128,-33),(205,'H',256,65535),
                                    (209,'h',-32768,-129),(206,'I',65536,2**31-1),
                                    (210,'i',-2**31,-32769)]:
                if lo <= val <= hi:
                    packet.extend(bytes([marker])+struct.pack('>'+fmt,val))
                    break
            else:
                raise ValueError(val)
        exp += [int(key[1:]),val]
    return array('source',packet) + array('expected',exp,'int32_t')


def generate(name, divisor):
    n = SIZES[name]//divisor
    assert n >= 1
    return '#include <stdint.h>\n#define COUNT '+str(n)+'\n'+globals()[name](n)
