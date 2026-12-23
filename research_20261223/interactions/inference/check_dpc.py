import hashlib,csv,subprocess,pathlib,sys
P=pathlib.Path
front=P('../../frontier/ai')
traces=P('../../scratch/traces/frontier_ai')
def replay(manifest,original):
 ref={(r['name'],r['kb'],r['mode']):r for r in csv.DictReader(open(front/original)) if r['width']=='1'}
 rows=[]
 for r in csv.DictReader(open(front/manifest)):
    f=traces/r['path']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
    cmd=['build/replay',str(f),r['name']]
    for s in csv.DictReader(subprocess.check_output(cmd,text=True).splitlines()):
        key=(s['case'],s['kb'],s['policy'])
        if key not in ref:continue
        for k in ('refs','owned','dual','read','write','dirty'):
            if s[k]!=ref[key][k]:raise ValueError((key,k,s[k],ref[key][k]))
        if s['changes']!=ref[key]['changed']:raise ValueError((key,'changes'))
        rows.append(s)
 return rows
if __name__=='__main__':
 for i,(name,csvfile) in enumerate([('first.csv','rings.csv'),('second.csv','rings2.csv')]):
    rows=replay(name,csvfile)
    print(name,len(rows),'matched',flush=True)
    with open(f'dpc_replica{i+1}.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(rows)
