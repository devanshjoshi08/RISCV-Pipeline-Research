"""Cross-check CBP counters, epoch boundaries and complete prediction streams."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import struct
import sys
from run import GROUPS,POLICIES

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
ROW=struct.Struct('<IIB')
LABELS={0:30,1:31,3:32}
CFG={'WINDOW_SIZE':1024,'FETCH_WIDTH':16,'FETCH_NUM_BRANCH':16,'FETCH_STOP_AT_INDIRECT':1,
     'FETCH_STOP_AT_TAKEN':1,'FETCH_MODEL_ICACHE':1,'PERFECT_BRANCH_PRED':0,
     'PERFECT_INDIRECT_PRED':1,'PIPELINE_FILL_LATENCY':10,'NUM_LDST_LANES':8,
     'NUM_ALU_LANES':16,'PERFECT_CACHE':0,'WRITE_ALLOCATE':1}


def check(ok,where):
    if not ok:
        raise ValueError(where)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def parse(folder,mode,ref):
    out=(folder/'sim.log').read_text()
    def scalar(key):
        matches=re.findall('^'+re.escape(key)+r'\s*=\s*(\d+)\s*$',out,re.M)
        check(len(matches)==1,(folder,key,matches))
        return int(matches[0])
    for key,expected in CFG.items():
        check(scalar(key)==expected,(folder,key))
    check('Read 2400000 instrs' in out and scalar('instructions')==2_400_000,folder)
    check(scalar('EPOCH COUNT')==7,folder)
    stats,=re.findall('^E23 (.*)$',out,re.M)
    s={k:int(v) for k,v in (token.split('=') for token in stats.split())}
    check(s.pop('policy')==mode,folder)
    check(s['updates']+s['pending']==s['predictions'] and
          0<=s['pending']<=s['peak']<=1024 and s['min_delay']>=11 and
          s['min_delay']*s['updates']<=s['delay_sum']<=s['max_delay']*s['updates'],folder)
    full_cond,full_errors=map(int,re.search(r'^CondDirect\s+(\d+)\s+(\d+)',out,re.M).groups())
    check(full_cond==s['predictions']==int(ref['conditional']) and full_errors==s['errors'],folder)
    for name in ('JumpDirect','JumpReturn','JumpIndirect','Not control'):
        check(int(re.search(r'^'+name+r'\s+\d+\s+(\d+)',out,re.M).group(1))==0,(folder,name))
    ep=[]
    for i,line in enumerate(out.split('EPOCH       Instr')[1].splitlines()[1:8]):
        fields=line.split()
        check(int(fields[0])==i and int(fields[1])==(400000 if i<6 else 0),folder)
        ep.append([int(fields[j]) for j in (2,4,5,10)])
    full=tuple(map(sum,zip(*ep,strict=True)))
    check(full==(scalar('cycles'),full_cond,full_errors,scalar('CycWP')),folder)
    check(ep[0][1]==int(ref['warmup_conditional']) and ep[-1][1:]==[0,0,0],folder)
    keys=('cycles','conditional','misses','wrong_path_cycles')
    result={'program':ref['group'],'mode':LABELS[mode],'policy':mode,'instructions':2_000_000}
    result.update({key:x-y for key,x,y in zip(keys,full,ep[0],strict=True)})
    result.update({'full_'+key:x for key,x in zip(keys,full,strict=True)})
    result.update(tail_cycles=ep[-1][0],**{k:v for k,v in s.items() if k not in ('predictions','errors')})
    data=(folder/'predictions.bin').read_bytes()
    check(len(data)==9*full_cond,folder)
    result.update(predictions_sha256=sha(data),log_sha256=sha((folder/'sim.log').read_bytes()))
    return result,ep,data


def verify(group,ref,work,branches,screen):
    br=(branches/(group+'.br')).read_bytes()
    check(sha(br)==ref['br_sha256'],group)
    results,epochs,payloads=zip(*(parse(work/'runs'/f'{group}_{mode}',mode,ref)
                                  for mode in POLICIES),strict=True)
    histories=[0,0,0]
    raw=age=0
    prev_full=True  # initial all-zero raw and encoded registers coincide
    changed=[0,0,0]
    new_errors=[0,0,0]
    ref_errors=[0,0,0]
    n=[0]*6
    err=[[0]*6 for _ in POLICIES]
    by_age=old_age_err=new_age_err=0
    streams=[ROW.iter_unpack(b) for b in payloads]
    for (pc,ordinal,y),*observations in zip(ROW.iter_unpack(br),*streams,strict=True):
        epoch=(ordinal-1)//400000
        n[epoch]+=1
        raw_err=(observations[0][2]>>1)!=y
        for i,(addr,history,flags) in enumerate(observations):
            if addr!=pc or history!=histories[i] or (flags&1)!=y or flags>3:
                raise ValueError((group,i,ordinal,pc,histories[i],y,addr,history,flags))
            miss=(flags>>1)!=y
            err[i][epoch]+=miss
            if epoch and history!=raw:
                changed[i]+=1
                ref_errors[i]+=raw_err
                new_errors[i]+=miss
        if epoch and histories[1]!=histories[2]:
            by_age+=1
            old_age_err+=(observations[2][2]>>1)!=y
            new_age_err+=(observations[1][2]>>1)!=y

        # Independent key computation from uncompressed history and run length.
        raw=((raw<<1)|y)&0x3fffffff
        repeat=(0,0x15555555,0x2aaaaaaa,0x3fffffff)[raw&3]
        full=(raw==repeat)
        if full:
            age=max(age-1,0) if prev_full else 127
            histories=[raw,raw^(age<<22),raw]
        elif (raw^repeat)&0x3fffff==0:
            collapsed=(raw&0x1fffffff)|((~repeat)&0x20000000)
            histories=[raw,collapsed,collapsed]
        else:
            histories=[raw]*3
        prev_full=full
    for i,result in enumerate(results):
        check([(e[1],e[2]) for e in epochs[i][:6]]==list(zip(n,err[i],strict=True)),group)
        mode=POLICIES[i]
        key=(group,mode)
        check((result['conditional'],changed[i])==screen[key],(group,mode,changed[i],screen[key]))
        result.update(changed_vs_raw=changed[i],raw_errors_on_changed=ref_errors[i],
                      errors_on_changed=new_errors[i],age_active=by_age,
                      errors_on_age=(None,new_age_err,old_age_err)[i])
    return results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('branches',type=Path)
    parser.add_argument('--groups',nargs='+',choices=GROUPS,default=GROUPS)
    args=parser.parse_args()
    refs={r['group']:r for r in read(ROOT/'external/reader.csv')}
    screen={(r['program'],int(r['mode'])):(int(r['conditional']),int(r['changed']))
            for r in read(ROOT/'e23/cbp23.csv')
            if r['w']=='30' and r['k']=='22' and r['delay']=='0' and
            r['p']==('1' if r['mode']=='0' else '2')}
    output=[]
    for group in args.groups:
        output.extend(verify(group,refs[group],args.work,args.branches,screen))
    writer=csv.DictWriter(sys.stdout,fieldnames=output[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(output)


if __name__=='__main__':
    main()
