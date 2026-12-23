import sys,csv,collections
def run(name,layout='base',exclude=None):
    old={(r['program'],r['layout'],r['mode'],r['origin'],r['type']):r for r in csv.DictReader(open(name+'.csv'))}
    agg=collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(name+'_insert.csv')):
        key=r['program'],r['layout'],r['mode'],r['origin'],r['type']
        if key in old:assert old[key]==r,(old[key],r)
        if r['layout']!=layout or r['program']==exclude:continue
        agg[r['mode'],r['type']].update({k:int(v) for k,v in r.items() if v.isdecimal()})
    print(name,layout,'exclude',exclude)
    print('policy I D ΔI ΔD cost1 cost4 cost16')
    for mode in dict.fromkeys(k[0] for k in agg):
        i=agg[mode,'i']['repeat']; d=agg[mode,'d']['repeat']
        before=agg['itp','i'];norm=before['inst']/1000
        di=i-before['repeat'];dd=d-agg['itp','d']['repeat']
        print(mode,*[round(v/norm,4) for v in (i,d,di,dd,di+dd,di*4+dd,di*16+dd)])
if __name__=='__main__':
 for p in sys.argv[1:]:
    run(p);run(p,'xor');run(p,exclude='whiskey')
