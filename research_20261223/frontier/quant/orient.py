import csv,itertools
print('sample                 cycle packed pdict16 praw32 p4raw4  spill')
for name,g in itertools.groupby(csv.DictReader(open('orient.csv')),lambda r:r['sample']):
 d={r['mode']:r for r in g};print(f'{name:25}',*[d[k]['bpw']for k in ('cycle','packed','p3dict16','p3raw32','p4raw4')],d['cycle']['spill'])
