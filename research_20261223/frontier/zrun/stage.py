from pathlib import Path
import hashlib,subprocess,zipfile,tarfile
work=Path('work');work.mkdir(exist_ok=True)
def fetch(src,name,sha,limit):
 p=work/name
 if not p.exists():
  subprocess.run(['curl','-fsSL','--max-time','180','--max-filesize',str(limit),src,'-o',str(p)],check=True)
 with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
 return p
tar=fetch('https://codeload.github.com/meta/zstd/tar.gz/refs/tags/v1.6.0','zstd.tgz','289bb207935e5b4f241239f9832e665fa6b9636c3f87f479e125371e13842b8e',5000000)
archive=fetch('https://mattmahoney.net/dc/silesia.zip','silesia.zip','7d1dd71bfecda66a0ca30d863ed031809f67ecf12717a60fe72c1cc39e28434e',80000000)
src=work/'zstd-1.6.0/lib/decompress'
if not src.exists():
 with tarfile.open(tar,'r:gz')as f:f.extractall(work,members=[m for m in f if m.isfile()and m.name.startswith('zstd-1.6.0/lib/')],filter='data')
def patch(s,key,ins,n=1):
 assert s.count(key)==n,(key,s.count(key),n)
 return s.replace(key,ins)
s=(src/'zstd_decompress_block.c').read_text()
k=s.index('ZSTD_decodeSequence(seqState_t* seqState')
a=s[:k];s=s[k:]
s=patch(s,'    seq_t seq;\n#if defined(__aarch64__)','    unsigned int action=0;\n    seq_t seq;\n#if defined(__aarch64__)')
s=patch(s,'U32 const ll0 = (llDInfo->baseValue == 0);','U32 const ll0 = (llDInfo->baseValue == 0);\n                action=1+ll0;',2)
key='offset = ofBase + ll0 + BIT_readBitsFast(&seqState->DStream, 1);'
s=patch(s,key,key+' action=(unsigned int)offset+1;',2)
s=patch(s,'    return seq;','    extracted(seq.litLength,seq.matchLength,seq.offset,action);\n    return seq;')
(work/'observe.c').write_text('extern void extracted(unsigned,unsigned,unsigned,unsigned);\n'+a+s)
s=(src/'zstd_decompress.c').read_text()
key='FORWARD_IF_ERROR(decodedSize, "Block decompression failure");'
s=patch(s,key,key+'\n        completed(decodedSize, cBlockSize, blockProperties.blockType);')
(work/'block.c').write_text('extern void completed(unsigned,unsigned,unsigned);\n'+s)
