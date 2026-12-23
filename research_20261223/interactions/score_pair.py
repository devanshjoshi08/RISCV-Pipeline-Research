#!/usr/bin/env python3
import collections,csv,sys,statistics
def score(paths):
    modes=collections.defaultdict(collections.Counter)
    gains=collections.defaultdict(dict)
    programs=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
    for path in paths:
        rows=list(csv.DictReader(open(path)))
        for r in rows:
            s=collections.Counter({k:int(v) for k,v in r.items() if v.isdecimal()})
            modes[r['mode']].update(s)
            programs[r['mode']][r['program'].split('.')[0]].update(s)
            gains[r['mode']][r['program']]=s['gated_fix']-s['gated_harm']
    for i,(name,s) in enumerate(modes.items()):
        if not i:
            print(' '.join(f'{k}={s[k]}' for k in 'instructions conditional paired errors single_errors paired_errors fresh_errors fresh_both_known'.split()))
            print('mode fix harm gated_fix gated_harm net net_pct fresh_net weak_net average_entries top')
        net=s['gated_fix']-s['gated_harm']
        tops=sorted(gains[name].items(),key=lambda kv:-kv[1])[:4]
        print(name,*[s[k] for k in 'fix harm gated_fix gated_harm'.split()],net,round(100*net/s['errors'],2),s['fresh_fix']-s['fresh_harm'],s['weak_fix']-s['weak_harm'],round(s['entries']/len(gains[name])),tops)
    print("mode programs equal_program_mean without_leela")
    for name,p in programs.items():
        def avg(exclude=None):
            return round(statistics.mean((s['gated_fix']-s['gated_harm'])*1000/s['instructions'] for code,s in p.items() if code!=exclude),4)
        print(name,len(p),avg(),avg('641'))
if __name__=='__main__':score(sys.argv[1:])
