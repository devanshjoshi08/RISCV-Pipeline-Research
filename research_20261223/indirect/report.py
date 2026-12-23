import csv,statistics
from pathlib import Path
folder=Path(__file__).resolve().parent
for ds in ['server','spec26','gtrace_v2']:
    v=list(csv.DictReader((folder/(ds+'_pilot.csv')).open()))
    a=[r for r in v if r['pc']=='0x0' and r['kind']=='7']
    print(ds,len(a))
    fields=['n',*[f'm{j}' for j in range(6)],'common','cold','new_target','new_pair','peerseen','remote','last','last4','last16','glob8']
    print(*fields);print(*[round(statistics.mean(1000*int(r[k])/int(r['measured'])for r in a),3)for k in fields])
    for r in sorted([r for r in v if r['pc']!='0x0'],key=lambda r:-int(r['baseline']))[:7]:
        print(r['trace'][:15],r['pc'],r['kind'],*[r[k]for k in ['n','baseline','m4','common','new_pair','peerseen','last4','last16','glob8']])
