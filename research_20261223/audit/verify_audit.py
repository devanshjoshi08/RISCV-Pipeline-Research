"""Check archived output relationships without re-running simulations."""
import csv
from pathlib import Path
from collections import Counter
H=Path(__file__).resolve().parent
def read(n):
    with (H/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def check(q,*s):
    if not q:raise ValueError(s)
def main():
    result=read('prefix_sample')+read('prefix_control')
    data=read('feature_stock')
    six=list(dict.fromkeys(r['trace'] for r in result))
    check(len(six)==6)
    by={(r['profile'],r['trace'],r['policy']):r for r in result}
    check(len(result)==len(by)==72)
    for r in result:
        if r['policy']=='2':
            check(all(int(r[k])==0 for k in ['flip','feature_diff','side_diff','proxy']),r)
            check(int(r['pairs'])==int(r['same']),r)
        else:
            check(r['pairs']==r['proxy'],r)
            check(not int(r['flip']) or r['profile']=='piece',r)
        check(r['trial']==by['large',r['trace'],'0']['trial'],r)
    for p in dict.fromkeys(r['profile'] for r in result):
        for q in '02':
            t=[r for r in result if r['profile']==p and r['policy']==q]
            keys='errors trial pairs same flip flip_same flip_early feature_diff chosen_diff side_diff'.split()
            print(p,q,*[sum(int(r[k]) for r in t) for k in keys])
    for r in data:
        if r['pc_address']!='0x0':continue
        if r['trace'] in six:
            ref=by['large',r['trace'],r['policy']]
            check(r['errors']==ref['errors'] and r['branches']==ref['cond'],r)
        key='data' if r['policy']=='0' else 'two'
        for k in ['_lost','_saved']:check(r['actual'+k]==r[key+k],r)
    for q in '02':
        t=[r for r in data if r['pc_address']=='0x0' and r['policy']==q and r['trace'] in six]
        print('feature',q,*[sum(int(r[k+'_saved'])-int(r[k+'_lost']) for r in t) for k in ('actual','data','one','two','at_decode','at_first','at_done','resolved_hint')])
    audit=read('cbp_raw_complete');check(all(r in audit for r in read('cbp_raw')))
    check(sum(int(r['n']) for r in audit)==124800000)
    snippets=read('btb_episodes')
    check(sum(int(r['same_reg_pc']) for r in snippets)==4782)
    check(sum(int(r['back_to_back']) for r in snippets)==4548)
    for r in snippets:check(r['same_pc']==r['occurrences'] and int(r['unique_record_hashes'])<=1)
    a=read('btb_audit')
    for mode in ('base','user','kernel','exclude_entry'):
        t=[x for x in a if x['policy']=='2' and x['mode']==mode]
        keys='hit any4 exact4 lead4_16 exact8 exact_next clean_log'.split()
        print('btb',mode,*[round(sum(1000*int(x[k])/int(x['measured']) for x in t)/14,3) for k in keys])
if __name__=='__main__':main()
