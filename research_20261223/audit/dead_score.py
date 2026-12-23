"""Compute paired rankings and draw-call counts for the fixed panel."""
from panel import PROFILES,DOMAINS,prereg,check,HERE
from draw_panel import MODES
from collections import Counter
import csv,hashlib,sys
COUNT='draws gates eligible skips other branches errors cycles changed added repaired same_pc duration_changed'.split()
def load(file):
    p=prereg()
    check(hashlib.sha256((HERE/'DEAD_PROTOCOL.md').read_bytes()).hexdigest()==(HERE/'dead_protocol.sha256').read_text().split()[0],'protocol')
    b={(r['profile'],r['trace']):r for r in csv.DictReader(open(HERE/'panel_pairs.csv'))}
    rows={}
    for x in csv.DictReader(open(file)):
        for k,v in x.items():
            if v.isdigit():x[k]=int(v)
        name=x['profile'];t=x['trace'];mode=x['mode'];a=b[name,t]
        check(mode in MODES and (name,t,mode)not in rows,(name,t,mode))
        check(x['input_sha256']==p[t][1] and x['archive_sha256']==a['archive_sha256'],(name,t,'digests'))
        check(x['branches']==int(a['branches']) and x['start']==int(a['roi_fetch']),(name,t,'prefix'))
        check(x['skips']==(0 if mode=='native'else 1 if mode=='one'else x['eligible']),(name,t,'suppression'))
        check(0<x['eligible']<=x['gates']<=x['draws']+x['skips'],(name,t,'gate'))
        check(x['changed']==x['added']+x['repaired'] and x['errors']==int(a['base_errors'])+x['added']-x['repaired'],(name,t,'error accounting'))
        if mode=='native':
            check(x['branch_sha256']==a['control_stream'] and x['cycles']==int(a['base_cycles']) and not x['changed'],(name,t,'control'))
        rows[name,t,mode]=x
    check(len(rows)==36,('incomplete',len(rows)))
    for name in PROFILES:
        for t in p:
            for k in ['first','cursor','when','pc','first_draw']:
                check(len({rows[name,t,m][k]for m in MODES})==1,(name,t,k))
    return rows
def main(path):
    z=load(path);groups=[d+'_0_2'for d in DOMAINS]
    for name in PROFILES:
        for mode in MODES:
            z[name,'@pooled',mode]={k:sum(z[name,t,mode][k]for t in groups)for k in COUNT}
    extra='error_gap cycle_gap error_reversal cycle_reversal'.split()
    writer=csv.writer(sys.stdout,lineterminator='\n')
    out=COUNT+['error_delta','cycle_delta','draws_delta']
    writer.writerow(['trace','mode']+extra+[p+'_'+k for p in PROFILES for k in out])
    for t in groups+['@pooled']:
        for mode in MODES:
            v=[]
            for name in PROFILES:
                x=z[name,t,mode];b=z[name,t,'native']
                v.extend([x[k]for k in COUNT]+[x[k]-b[k] for k in ['errors','cycles','draws']])
            def gaps(m):return [z['pip',t,m][k]-z['runlts',t,m][k]for k in ['errors','cycles']]
            gap=gaps(mode);base=gaps('native')
            writer.writerow([t,mode,*gap,*[int(a*b<0)for a,b in zip(gap,base)],*v])
if __name__=='__main__':main(sys.argv[1]if len(sys.argv)>1 else 'dead_pairs.csv')
