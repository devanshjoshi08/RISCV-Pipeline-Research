"""Account direct boundary nets from the SPEF map; no double counting downstream segments."""
from pathlib import Path
from collections import defaultdict
import csv
import re
import sys

def extract(path):
    names={}
    groups=defaultdict(dict)
    scale=None
    for line in path.open():
        if not line.startswith('*'): continue
        if line.startswith('*C_UNIT '):
            _,base,unit=line.split()
            scale=float(base)*{'PF':1000,'FF':1}[unit.upper()]
        elif line[1:2].isdigit():
            idx,name=line.rstrip().split(None,1)
            names[idx]=name
        elif line.startswith('*D_NET '):
            _,net,cap=line.split()
            net=names.get(net,net).replace(chr(92),'')
            match=re.fullmatch(r'(direction_q|history_q|fetch_pc|fetch_h|saved_h|directions)\[(\d+)\]',net)
            if match:
                group,bit=match.groups()
                assert int(bit) not in groups[group]
                groups[group][int(bit)]=float(cap)*scale
    return groups

def write(path,rows):
    with open(path,'w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

if __name__=='__main__':
    details,summary=[],[]
    for d in ['raw_serial','phase_split','phase12']:
        for stage in ["fixed_default"] + (["drt"] if (Path(sys.argv[1])/d/"drt.spef").is_file() else []):
            data=extract(Path(sys.argv[1])/d/(stage+'.spef'))
            for k,width in dict(direction_q=2,history_q=30,fetch_pc=32,fetch_h=30,saved_h=60,directions=2).items():
                assert 0<len(data[k])<=width, (d,k)
                caps=data[k]
                for bit in sorted(caps):
                    details.append(dict(design=d,stage=stage,signal=k,bit=bit,cap_ff=caps[bit]))
                summary.append(dict(design=d,stage=stage,signal=k,width=width,annotated=len(caps),
                                    total_ff=round(sum(caps.values()),5),peak_ff=max(caps.values())))
    write('bus_capacitance.csv',summary)
    write('net_capacitance.csv',details)
