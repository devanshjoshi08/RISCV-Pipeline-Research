"""Rebuild integer timing and error counts from retained logs, without raw inputs."""
from pathlib import Path
import csv
import hashlib
import json
import lzma
import re

HERE=Path(__file__).resolve().parent


def require(valid,what):
    if not valid:
        raise ValueError(what)


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def verify(folder,groups,modes):
    logs=json.loads(lzma.decompress((folder/'logs.json.xz').read_bytes()))
    results=rows(folder/'results.csv')
    want={(group,policy) for group in groups for policy in modes}
    require(len(results)==len(want)==len(logs),folder)
    for r in results:
        g,p=r['program'],int(r['policy'])
        want.remove((g,p))
        key=f'{g}_{p}'
        text=logs[key]
        require(hashlib.sha256(text.encode()).hexdigest()==r['log_sha256'],key)
        require(int(r['mode'])==modes[p],key)
        fields=dict(re.findall(r'^(cycles|instructions|CycWP)\s*=\s*(\d+)\s*$',text,re.M))
        require(int(fields['instructions'])==2_400_000 and int(r['instructions'])==2_000_000,key)
        total,wrong=map(int,re.search(r'^CondDirect\s+(\d+)\s+(\d+)',text,re.M).groups())
        header=re.search(r'^EPOCH\s+Instr\s+Cycles.*$',text,re.M)
        ep=[row.split() for row in text[header.end():].strip().splitlines()[:7]]
        require([int(row[0]) for row in ep]==list(range(7)),key)
        require([int(row[1]) for row in ep]==[400_000]*6+[0],key)
        for i,label,n in ((2,'cycles',int(fields['cycles'])),(4,'conditional',total),
                          (5,'misses',wrong),(10,'wrong_path_cycles',int(fields['CycWP']))):
            values=[int(row[i]) for row in ep]
            require(sum(values)==n==int(r['full_'+label]),(key,label))
            require(sum(values[1:])==int(r[label]),(key,label))
        require(int(ep[-1][2])==int(r['tail_cycles']),key)
        info,=re.findall(r'^E23 (.*)$',text,re.M)
        stats=dict(token.split('=') for token in info.split())
        require(int(stats.pop('predictions'))==total and int(stats.pop('errors'))==wrong,key)
        require(all(r[name]==v for name,v in stats.items()),key)
        require(total==int(r['updates'])+int(r['pending']),key)
    require(not want,folder)
    print(folder.name,len(results),'logs, epochs and aggregate counters checked')


if __name__=='__main__':
    groups=('int','fp','media','compress','infra','web')
    verify(HERE.parent/'cbp-time',groups,{0:30,1:31,3:32})
    verify(HERE,groups,{0:30,1:31,3:32,4:33})
