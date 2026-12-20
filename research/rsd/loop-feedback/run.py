"""Build the compact predictor in scratch, validate inputs, run and check all rows."""
import argparse
import csv
import hashlib
import io
import lzma
import os
from pathlib import Path
import struct
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
GROUPS={'trace0':'rvdev','exttrace':'rvdev','trace-unseen':'rvnew','trace-pair-b':'pair-b'}
RECORD=struct.Struct('<IIB')
BASE='program conditional source'
COLUMNS={
    'R':(BASE+' main main_bypass loop loop_bypass raw phase small_raw small_phase adj_raw adj_phase'
         ' used wrong pending_overrides saved_raw cost_raw pending_saved_raw pending_cost_raw'
         ' saved_phase cost_phase pending_saved_phase pending_cost_phase').split(),
    'D':(BASE+' delay bypass pending_pc pending_one pending_multi max_pc sum_pc peak_window sum_window'
         ' used wrong pending_overrides same_edge min_cycles max_cycles sum_cycles adjacent_decrease').split()}


def check(ok,detail):
    if not ok:
        raise ValueError(detail)


def rows(f):
    with f.open() as src:
        return list(csv.DictReader(src))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(work,root):
    code=(ROOT/'compact/tage.hpp').read_text()
    check(digest(code.encode())=='e3819f3f77d5c0c50c8baf3490335ac5b800b74336fbcca961a53c49c58aefdc','CompactTage')
    check(digest((ROOT/'compact/loop.hpp').read_bytes())=='731edcaf904588fd4ec8d9514a223627d54604b3dbe78545770ab009f4a28435','LoopControl')
    check(digest((ROOT/'e23/phase.hpp').read_bytes())=='434d88daa872a7ef437967d3b879147faf787b3ca08f7e4b44ed906d2576a8d7','Phase')
    for a,b in [('CompactTage','SmallerTage'),('RSD_COMPACT_TAGE_HPP','RSD_SMALLER_TAGE_HPP'),
                ('array<U8,512> base','array<U8,256> base'),(' & 511u;',' & 255u;'),
                ('512*2 +','256*2 +'),('== 4096','== 3584')]:
        check(a in code,a)
        code=code.replace(a,b)
    generated=root/'e23a/Processor/Src/smaller.hpp'
    if generated.exists():
        check(code==generated.read_text(),generated)
    (work/'smaller.hpp').write_text(code)
    cmd=[os.environ.get('CXX','c++'),'-std=c++17','-Wall','-Wextra','-Werror','-O3','-I'+str(work),
         HERE/'feedback.cpp','-o',work/'feedback']
    subprocess.run(cmd,check=True,env={**os.environ,'TMPDIR':str(work)})


def inputs(root):
    manifest={r['program']:r for r in rows(ROOT/'lengths/inputs.csv') if r['cohort'] in ('rvdev','rvnew')}
    check(len(manifest)==26,'lengths manifest')
    pair=next(r for r in rows(ROOT/'extended/pair-b/branches.csv') if r['program']=='cnt')
    fingerprint=next(r for r in rows(ROOT/'extended/streams.csv') if r['program']=='cnt')
    result={}
    for folder,cohort in GROUPS.items():
        for path in sorted((root/folder).glob('*.br')):
            if cohort=='pair-b' and path.stem!='cnt':
                continue
            data=path.read_bytes()
            p=path.stem if cohort!='pair-b' else 'cnt-B'
            if p=='cnt-B':
                packed=b''.join(struct.pack('<H',pc|y) for pc,i,y in RECORD.iter_unpack(data))
                check(digest(packed)==fingerprint['stream_sha256_b'],p)
                instructions=int(pair['instructions'])
                n=int(pair['conditional'])
            else:
                ref=manifest[p]
                check(ref['cohort']==cohort and ref['br_sha256']==digest(data),path)
                instructions=int(ref['instructions'])
                n=int(ref['branches'])
            check(p not in result and len(data)==9*n and RECORD.unpack_from(data,len(data)-9)[1]<=instructions,path)
            result[p]=(path,dict(group=cohort,program=p,instructions=instructions,conditional=n,sha256=digest(data)))
    check(len(result)==27,'input count')
    return result


def measured(work,inputs):
    """Map each retired branch to its read and table-service cycles."""
    names={p for p,(path,_) in inputs.items() if path.parent.name=='trace0'}
    paths={p:[] for p in sorted(names)}
    source=p=None
    def finish():
        if source in ('global','hybrid'):
            path=work/f'{source}-{p}.bin'
            buf=bytearray()
            previous=-1
            for (pc,ordn,y),(k,a,b) in zip(RECORD.iter_unpack(inputs[p][0].read_bytes()),retired,strict=True):
                clock,s,t=served[k]
                check(k>previous and k//2<clock and pc==a==s and y==b==t,(source,p,k,ordn))
                previous=k
                buf+=struct.pack('<II',k//2,clock)
            path.write_bytes(buf)
            paths[p].extend([source,path])
    with lzma.open(ROOT/'e19/observations.txt.xz','rt') as stream:
        for line in stream:
            if line.startswith('RUN '):
                finish()
                _,source,p=line.split()
                served={}
                retired=[]
                last=-1
            elif line.startswith('T19 '):
                fields=line.split()
                c,k,a,b=map(int,(fields[1],fields[2],fields[3],fields[6]))
                check(c>last and k not in served,(source,p,c,k))
                last=c
                served[k]=(c,a,b)
            elif line.startswith('B19 '):
                fields=line.split()
                retired.append(tuple(map(int,(fields[1],fields[3],fields[7]))))
    finish()
    check(len(paths)==11 and all(set(s[::2])=={'hybrid','global'} and len(s)==4 for s in paths.values()),'schedules')
    return paths


def run(work,data):
    schedules=measured(work,data)
    results={'D':[],'R':[]}
    for p,(path,meta) in data.items():
        cmd=[work/'feedback',p,path,*schedules.get(p,[])]
        for line in subprocess.check_output(cmd,text=True).splitlines():
            key,*values=line.split(',')
            row=dict(zip(COLUMNS[key],values,strict=True))
            check(row['program']==p and int(row['conditional'])==meta['conditional'],p)
            results[key].append(row)
    check(len(results['R'])==121*27+6*22 and len(results['D'])==11*27+4*22,'grid')
    prior={(r['program'],r['delay'],r['encoding'],r['model']):r for r in rows(ROOT/'lengths/counts.csv')
           if r['cohort'] in ('rvdev','rvnew') and r['schedule']=='2-5-12-30' and r['encoding'] in ('raw','phase')}
    count=0
    for r in results['R']:
        if r['program']=='cnt-B' or r['loop']!='0' or r['main_bypass']!='0' or r['main'] not in ('0','16'):
            continue
        for encoding in ('raw','phase'):
            for model,field in [('tage',encoding),('small','small_'+encoding),('loop','adj_'+encoding)]:
                ref=prior[r['program'],r['main'],encoding,model]
                check(ref['misses']==r[field] and ref['branches']==r['conditional'],(r,ref))
                if model=='loop':
                    check((r['used'],r['saved_'+encoding],r['cost_'+encoding])==
                          (ref['loop_used'],ref['loop_saved'],ref['loop_cost']),(r,ref))
                count+=1
    check(count==len(prior)==312,'anchors')
    print('Checked',count,'independent length-study anchors,',len(results['R']),'predictions rows,',
          len(results['D']),'delay rows.')
    return results


def publish(path,records,save):
    f=io.StringIO()
    writer=csv.DictWriter(f,fieldnames=records[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    data=f.getvalue().encode()
    if save:
        path.write_bytes(lzma.compress(data) if path.suffix=='.xz' else data)
    stored=path.read_bytes()
    check((lzma.decompress(stored) if path.suffix=='.xz' else stored)==data,path)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--save',action='store_true',help='refresh archived tables after all checks pass')
    args=parser.parse_args()
    data=inputs(args.root.resolve())
    with tempfile.TemporaryDirectory(prefix='scratch.',dir=HERE) as tmp:
        work=Path(tmp)
        build(work,args.root.resolve())
        results=run(work,data)
    publish(HERE/'inputs.csv',[v for _,v in data.values()],args.save)
    publish(HERE/'delays.csv',results['D'],args.save)
    publish(HERE/'counts.csv.xz',results['R'],args.save)


if __name__=='__main__':
    main()
