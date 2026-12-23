"""Score only the preregistered panel. Negative gaps favor PIP."""
from panel import PROFILES,DOMAINS,prereg,check
from collections import Counter
import csv,sys
def data(path):
    inputs=prereg()
    records={}
    for r in csv.DictReader(open(path)):
        profile=r['profile'];trace=r['trace']
        check((profile,trace) not in records and profile in PROFILES and trace in inputs,'invalid pair')
        check(r['input_sha256']==inputs[trace][1],'trace digest')
        records[profile,trace]=r
    check(len(records)==12,('incomplete panel',len(records)))
    return records
def winner(gap):return 'pip'if gap<0 else 'runlts'if gap>0 else 'tie'
def main(path):
    records=data(path);values={}
    for t in [d+'_0_2' for d in DOMAINS]:
        a,b=(records[p,t]for p in PROFILES)
        for k in ['arch_sha256','input_sha256','trigger_pc','trigger_ordinal','branches']:check(a[k]==b[k],(t,k))
        agg=Counter(branches=int(a['branches']))
        for r in (a,b):
            for k in ['base_errors','trial_errors','base_cycles','trial_cycles','error_delta','cycle_delta','changed','added','repaired']:
                agg[r['profile']+'_'+k]=int(r[k])
            check(int(r['error_delta'])==int(r['trial_errors'])-int(r['base_errors'])==int(r['added'])-int(r['repaired']),(t,r))
            check(int(r['changed'])==int(r['added'])+int(r['repaired'])and int(r['cycle_delta'])==int(r['trial_cycles'])-int(r['base_cycles']),t)
        values[t]=agg
    total=Counter()
    for z in values.values():total.update(z)
    values['@pooled']=total
    keys=[]
    for m in ['errors','cycles']:
        keys += [m+'_'+k for k in ['base_gap','trial_gap','movement','base_winner','trial_winner','reversed']]
    heads=list(total.keys())
    out=csv.writer(sys.stdout,lineterminator='\n');out.writerow(['sample']+keys+heads)
    for t,z in values.items():
        result=[]
        for m in ['errors','cycles']:
            g=[z['pip_'+mode+'_'+m]-z['runlts_'+mode+'_'+m]for mode in ['base','trial']]
            result += [*g,g[1]-g[0],winner(g[0]),winner(g[1]),int(g[0]*g[1]<0)]
        out.writerow([t]+result+[z[k] for k in heads])
if __name__=='__main__':main(sys.argv[1]if len(sys.argv)>1 else 'panel_pairs.csv')
