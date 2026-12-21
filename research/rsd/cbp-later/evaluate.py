"""Re-derive all later-window keys and errors against the independent branch files."""
from pathlib import Path
import argparse
import csv
import gzip
import io
import json
import lzma
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'cbp-time'))
from verify import LABELS,GROUPS,ROW,check,parse,read,sha

MAP={0:30,1:31,3:32,4:33}
LABELS.update(MAP)  # Extend the imported parser in this process only.


def step(raw,was_full,age,p):
    # Compute each history directly from raw outcomes. Unlike the simulator
    # this does not decode a compact state to reconstruct prior bits.
    pattern=((0,0x3fffffff)[raw&1] if p==1 else
             (0,0x15555555,0x2aaaaaaa,0x3fffffff)[raw&3])
    if raw==pattern:
        age=max(0,age-1) if was_full else 127
        return raw^(age<<22),raw,True,age
    if (raw^pattern)&0x3fffff==0:
        h=(raw&0x1fffffff)|((~pattern)&0x20000000)
        return h,h,False,0
    return raw,raw,False,0


def check_group(work,g,ref,logs):
    gz=(work/'windows'/(g+'.gz')).read_bytes()
    check(sha(gz)==ref['input_sha256'] and sha(gzip.decompress(gz))==ref['record_sha256'],g)
    branch=(work/'branches'/(g+'.br')).read_bytes()
    check(sha(branch)==ref['br_sha256'] and len(branch)==9*int(ref['conditional']),g)
    output=[]
    for policy,mode in MAP.items():
        name=f'{g}_{policy}'
        case=work/'runs'/name
        result,epochs,data=parse(case,policy,ref)
        result['mode']=mode
        logs[name]=(case/'sim.log').read_text()
        output.append((result,epochs,data))
    histories=[0]*4
    was1=was2=True
    raw=age1=age2=0
    count=[0]*6
    errors=[[0]*6 for _ in MAP]
    changed=[0]*4
    changed_errors=[0]*4
    raw_on_change=[0]*4
    pair_exposed=[0,0]
    pair_errors=[0,0]
    pair_base_errors=[0,0]
    previous=0
    for (pc,i,y),*records in zip(ROW.iter_unpack(branch),*(ROW.iter_unpack(d) for _,_,d in output),strict=True):
        check(previous<i<=2400000 and y in (0,1) and pc%4==0,g)
        previous=i
        e=(i-1)//400000
        count[e]+=1
        wrong=[False]*4
        for j,(addr,h,flags) in enumerate(records):
            if addr!=pc or h!=histories[j] or (flags&1)!=y or flags>3:
                raise ValueError((g,i,j,h,histories[j],flags,y,addr,pc))
            wrong[j]=((flags>>1)!=y)
            errors[j][e]+=wrong[j]
            if e and h!=raw:
                changed[j]+=1
                changed_errors[j]+=wrong[j]
                raw_on_change[j]+=wrong[0]
        if e:
            for pos,k in enumerate((2,3)):
                if histories[1]!=histories[k]:
                    pair_exposed[pos]+=1
                    pair_errors[pos]+=wrong[1]
                    pair_base_errors[pos]+=wrong[k]
        raw=((raw<<1)|y)&0x3fffffff
        histories[0]=raw
        histories[1],histories[2],was2,age2=step(raw,was2,age2,2)
        histories[3],_,was1,age1=step(raw,was1,age1,1)
    rows=[]
    for j,(r,epochs,_) in enumerate(output):
        check([(z[1],z[2]) for z in epochs[:6]]==list(zip(count,errors[j],strict=True)),(g,j))
        r.update(changed_vs_raw=changed[j],errors_on_changed=changed_errors[j],
                 raw_errors_on_changed=raw_on_change[j],age_active=pair_exposed[0],
                 errors_on_age=(None,pair_errors[0],pair_base_errors[0],None)[j],
                 period_difference=pair_exposed[1],
                 errors_on_period_difference=(None,pair_errors[1],None,pair_base_errors[1])[j])
        rows.append(r)
    return rows


def serialize(rows):
    f=io.StringIO()
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue().encode()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args()
    work=args.work.resolve()
    refs=read(work/'inputs.csv')
    if (work/'extra.csv').exists():
        refs+=read(work/'extra.csv')
    indexed={r['group']:r for r in refs}
    check(len(indexed)==len(refs)==len(GROUPS),'input count')
    attempts=read(work/'runs.csv')
    passed={(r['group'],int(r['policy'])) for r in attempts if r['status']=='pass'}
    check(passed=={(g,p) for g in GROUPS for p in MAP},'missing runs')
    results=[]
    logs={}
    for g in GROUPS:
        results+=check_group(work,g,indexed[g],logs)
    print('Validated',len(results),'simulations and',
          sum(r['full_conditional'] for r in results),'branch records.')
    for name,items in [('inputs',[indexed[g] for g in GROUPS]),('results',results)]:
        payload=serialize(items)
        target=HERE/(name+'.csv')
        if args.save:
            target.write_bytes(payload)
        check(target.read_bytes()==payload,target)
    archive=HERE/'logs.json.xz'
    if args.save:
        archive.write_bytes(lzma.compress(json.dumps(logs,sort_keys=True).encode()))
        for filename in ('attempts.csv','runs.csv'):
            (HERE/filename).write_bytes((work/filename).read_bytes())
    check(json.loads(lzma.decompress(archive.read_bytes()))==logs,archive)


if __name__=='__main__':
    main()
