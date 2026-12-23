from pathlib import Path
import hashlib,os,subprocess,urllib.request as url
root=Path(__file__).resolve().parent
stage=root/'temp/ng'
commit='2c5284ee1b3e1909d8de6808a0b809d44f6401e2'
repo=f'https://raw.githubusercontent.com/AmpereComputing/cbp-ng/{commit}/'
pins={'LICENSE':'c52d6c7bd1fd6d970bc5f492bd2158fa9642629b0ccc823c55e49a0fe6a5259a','seznec_cbp2025.h':'f1d932a82054a430be46a79c172c721b1368e8b2f0c2e28aca0c8cf0eab548fb'}
def fresh():
 stage.mkdir(parents=True,exist_ok=True)
 for name,key in pins.items():
   f=stage/name
   raw=f.read_bytes() if f.exists() else url.urlopen(repo+name).read()
   assert hashlib.sha256(raw).hexdigest()==key
   if not f.exists():f.write_bytes(raw)
 return (stage/'seznec_cbp2025.h').read_text()
def patch(code):
 lines=code.splitlines(keepends=True)
 # Site order in the pinned source. Keys use branch id and callback location.
 keys=[1819,1837,1842,1856,1860,1864,1880,1881,1891,1916,1947,1948,1949,1964,1969]
 for slot,number in enumerate(keys):
   line=lines[number-1]
   assert line.count('MYRANDOM ()')==1
   lane=['0','i','i','0','0','0','0','0','i','i*2+j','gate::placed_bank','gate::placed_bank','gate::placed_bank','i*2+j','i*2+j'][slot]
   lines[number-1]=line.replace('MYRANDOM ()',f'(gate::seed<0?MYRANDOM ():gate::number({slot},{lane}))')
 lines[1880]=lines[1880].replace('& 3)','& (gate::mode==gate::DEEP?1:3))')
 lines[1890]='            if(gate::mode==gate::PRE&&gate::reject(i))continue;\n'+lines[1890]+'            if(gate::mode!=gate::PRE&&gate::reject(i))continue;\n'
 assert lines[1942].strip()=='NA++;'
 lines[1942]+='                        gate::placed(i);\n'
 code=''.join(lines)
 needle='    update(PC, resolveDir, pred_taken, branchTarget, pred_time_history);'
 assert code.count(needle)==1
 code=code.replace(needle,'    gate::observe(seq_no,PC,resolveDir,GGI[0],GTAG,m,ghist,pred_time_history.ptghist);\n'+needle)
 assert code.count('int MaxNALLOC =')==1
 return code.replace('int MaxNALLOC =','gate::enter();int MaxNALLOC =')
variants=['native','mod32','mask64','zero32','wide','hyst','widehyst','wide2','modhyst']
def directory(variant):
 assert variant in variants
 return stage if variant=='native' else stage/variant
def adjust(source,variant):
 assert variant in variants
 shift='((long long) ((1 << length[i]) - 1))'
 assert source.count(shift)==2
 if variant in ('mod32','modhyst'):
  source=source.replace(shift,'((1ULL << (length[i] & 31)) - 1)')
 if variant in ('wide','mask64','zero32','widehyst','wide2'):
  source=source.replace(shift,'((1ULL << length[i]) - 1)')
 if variant=='zero32':source=source.replace('  int GH;','  uint32_t GH;')
 if variant in ('wide','widehyst','wide2'):
  assert source.count('  int GH;')==1
  source=source.replace('  int GH;','  uint64_t GH;')
 if variant in ('hyst','widehyst','wide2','modhyst'):
  assert source.count('#define HYSTSHIFT 1 ')==1
  source=source.replace('#define HYSTSHIFT 1 ','#define HYSTSHIFT '+('2' if variant=='wide2' else '3')+' ')
 return source
def build(variant='native',san=False):
 source=adjust(fresh(),variant)
 dest=directory(variant);dest.mkdir(parents=True,exist_ok=True)
 if variant!='native':
  (dest/'seznec_cbp2025.h').write_text(source)
  (dest/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 (dest/'patched.h').write_text(patch(source))
 prefix=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 targets=[('san',['-DUNTOUCHED','-fsanitize=undefined','-O1','-g'])] if san else [('stock',['-DUNTOUCHED']),('trial',[])]
 for name,flags in targets:
   cmd=[os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-Wno-unused-variable','-Wno-unused-but-set-variable','-I'+prefix+'/include','-L'+prefix+'/lib','-I'+str(dest),*flags,'ng.cc','-lz','-llzma','-lzstd','-o',dest/name]
   subprocess.run(cmd,cwd=root,check=True)
if __name__=='__main__':build()
