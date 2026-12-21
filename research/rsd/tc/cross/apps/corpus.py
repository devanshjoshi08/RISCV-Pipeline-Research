"""Derive complete answer bytes from real data without running a benchmark binary."""
import ast
import io
import re
import tomllib
from xml.parsers import expat

SIZES = {
    'smaz': (24576,16384,12288,8192,4096),
    'quadsort': (12288,8192,6144,4096,2048),
    'tinyregex': (768,512,384,256,192,128,96,64,32),
    'gifstb': (136,128,120,112,96,80,64),
    'tomlc99': (96,80,64,48,40,32,24,16),
    'yxml': (28672,24576,20480,16384,12288,8192,4096),
}
QUERIES = [rb'^CURL[A-Z]*_',rb'_[A-Z]+_',rb'\d+\.\d+',rb'\s+-\s+',rb'8\.\d+\.\d+$']
ENTRY = {'smaz':['smaz_compress','smaz_decompress'], 'quadsort':['quadsort_swap32'],
         'tinyregex':['re_compile','re_matchp'], 'gifstb':['stbi_load_from_memory'],
         'tomlc99':['toml_parse','toml_free','toml_table_at','toml_raw_in','toml_raw_at'],
         'yxml':['yxml_init','yxml_parse','yxml_eof']}
def smaz(src,size):
    text=(src/'11.txt').read_bytes()
    k=text.index(b'CHAPTER I.')
    text=text[k:k+size]
    assert len(text)==size and text.isascii()
    # Use the format's decoding vocabulary, independent of the encoder's hash table.
    words=(src/'smaz.c').read_text().split('Smaz_rcb[254] = {',1)[1].split('};',1)[0]
    codes={w.encode():i for i,w in enumerate(ast.literal_eval('['+words+']'))}
    assert len(codes)==254
    out=bytearray()
    raw=bytearray()
    def flush():
        if raw:
            out.extend(b'\xfe' if len(raw)==1 else bytes([255,len(raw)-1]))
            out.extend(raw)
            raw.clear()
    pos=0
    while pos<len(text):
        for length in range(min(7,len(text)-pos),0,-1):
            code=codes.get(text[pos:pos+length])
            if code is not None:
                flush()
                out.append(code)
                pos+=length
                break
        else:
            raw.append(text[pos])
            pos+=1
            if len(raw)==256:
                flush()
    flush()
    return text,bytes(out),size,{}
def quadsort(src,size):
    rows=(src/'tags').read_bytes().splitlines()[:size]
    docs=[line.split(b'\t')[1] for line in rows]
    dictionary={s:k for k,s in enumerate(sorted(set(docs)))}
    order=sorted(range(len(rows)),key=docs.__getitem__)
    return (bytes(dictionary[s] for s in docs),
            b''.join(i.to_bytes(2,'little') for i in order),len(rows),{'DOCS':len(dictionary)})
def tinyregex(src,size):
    rows=[r for r in (src/'symbols-in-versions').read_bytes().splitlines() if r and not r.startswith(b' ')]
    assert len(rows)>size and max(map(len,rows))<255
    sample=[rows[i*(len(rows)-1)//(size-1)] for i in range(size)]
    expected=bytearray()
    for q in QUERIES:
        for r in sample:
            m=re.search(q,r)
            expected.extend((m.start(),len(m[0])) if m else (255,0))
    return (b'\0'.join(sample)+b'\0',bytes(expected),size,{'Q':len(QUERIES)})
def gifstb(src,size):
    from PIL import Image
    image=Image.open(src/'astronaut.png').convert('L').resize((size,size),Image.Resampling.LANCZOS)
    gif=io.BytesIO()
    image.save(gif,format='GIF',optimize=False,interlace=True)
    data=gif.getvalue()
    assert Image.open(io.BytesIO(data)).convert('L').tobytes()==image.tobytes()
    return data,image.tobytes(),size*size,{'SIDE':size}
def tomlc99(src,size):
    raw=(src/'Cargo.lock').read_text().split('[[package]]')
    text='[[package]]'.join(raw[:size+1])
    parsed=tomllib.loads(text)
    assert set(parsed)=={'version','package'} and len(parsed['package'])==size
    fields=[str(parsed['version'])]
    for pkg in parsed['package']:
        assert {'name','version'}<=pkg.keys()<={'name','version','source','checksum','dependencies'}
        for k in ('name','version','source','checksum'):
            fields.append('"'+pkg[k]+'"' if k in pkg else '')
        for value in pkg.get('dependencies',[]):
            fields.append('"'+value+'"')
        fields.append('')
    return text.encode()+b'\0',('\0'.join(fields)+'\0').encode(),size,{}
def yxml(src,size):
    data=(src/'en.xml').read_bytes()[:size].rsplit(b'\n',1)[0]+b'\n'
    out=bytearray()
    stack=[]
    def opened(name,attrs):
        stack.append(name)
        out.extend(b'\1'+name.encode()+b'\0')
        for k,v in zip(attrs[::2],attrs[1::2]):
            out.extend(b'\4'+k.encode()+b'\0'+v.encode()+b'\0')
    def closed(name):
        assert stack.pop()==name
        out.extend(b'\3')
    p=expat.ParserCreate()
    p.ordered_attributes=True
    p.StartElementHandler=opened
    p.EndElementHandler=closed
    p.CharacterDataHandler=lambda text:out.extend(text.encode())
    p.Parse(data,False)
    suffix=''.join('</'+name+'>' for name in reversed(stack)).encode()
    p.Parse(suffix,True)
    return data+suffix,bytes(out),len(data),{'CLOSE_BYTES':len(suffix)}
def generate(src,name,size):
    raw,oracle,count,defines=globals()[name](src/name,size)
    def arr(key,data):
        return 'static const unsigned char '+key+'[] = {\n'+''.join(
            ','.join(map(str,data[i:i+64]))+',\n' for i in range(0,len(data),64))+'};\n'
    preamble=''.join('#define '+k+' '+str(v)+'\n' for k,v in dict(N=count,**defines).items())
    if name=='tinyregex':
        preamble+=arr('queries',b'\0'.join(QUERIES)+b'\0')
    return preamble+arr('input',raw)+arr('expected',oracle),raw,oracle,count
