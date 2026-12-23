"""Valid-candidate Berti replay and explicit deployed shift-mask control."""
import difflib,warm_gate as g
from warm_gate import *
from warm_replay import decode
BERTI=D/'prefetcher/berti'
PATCH=g.patch_src
def berti(arm):
    p=BERTI/'berti.cc'
    assert sha(p)=='d1b818b37afd282245f9633e1f19b81d81bd689a2f990340153846dd2a7a4569'
    original=p.read_text()
    out=[];site=0
    for line in original.splitlines(keepends=True):
        if '((((uint64_t)1 << 'in line and 'pf_offset) & u_vector' not in line:
            x=('i','i','i','j')[site]
            term=f'(((uint64_t)1 << {x}) & u_vector)'
            if arm=='clean':
                added=f'static_cast<uint64_t>({x}) < 64 && '+term
            elif arm=='metered':
                added=f'zig::meter.check(intern_->warmup,{site},static_cast<uint64_t>({x}),u_vector)'
            else:raise ValueError
            line=subst(line,term,added)
            if arm=='metered':line+='              zig::meter.possible();\n'
            site+=1
        elif 'if (prefetched) {'in line and arm=='metered' and line.startswith('                  '):
            line+='                    zig::meter.success(current_core_cycle,addr,ip,pf_addr);\n'
        out.append(line)
    assert site==4
    s=''.join(out)
    if arm=='clean':
        (HERE/'zig_valid.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),s.splitlines(True),'dpc4/prefetcher/berti/berti.cc','guarded/prefetcher/berti/berti.cc')))
    else:
        assert s.count('zig::meter.success')==4
        s='#include "zig_meter.hh"\n'+s
    return subst(s,'#include "berti.h"',f'#include "{BERTI}/berti.h"')
def job(t,arm,policies):
    s=berti(arm)
    def src():
        x=PATCH();x['prefetcher_berti_berti']=s;return x
    g.patch_src=src;exe=build(t)
    for policy in policies:
        out=[]
        for a in (0,1):
            x=run(t,exe,a,policy);out.append(x)
            stream=decode(x)
            if policy==4:
                roi=json.loads((t/'j').read_text())[0]['roi']
                (HERE/f'zig{a}.json').write_text(json.dumps(roi,sort_keys=True)+'\n')
            print('highva',policy,a,*[sum((e[2]>>63)and e[7]==phase for e in stream)for phase in (1,0)],sep=',',file=sys.stderr,flush=True)
            if policy==5:
                r=next(x for x in csv.DictReader((HERE/'warm_gate.csv').open())if x['policy']=='0'and int(x['alt_stops'])==a)
                for k,f in [('pf','pf'),('schedule','fetch'),('hit','events')]:assert sha(t/k)==r[f],(k,sha(t/k),r[f])
            if arm=='metered':
                for line in (t/'zig').read_text().splitlines():print('site',policy,a,line,sep=',',file=sys.stderr,flush=True)
        analyse(policy,*out)
if __name__=='__main__':
    print((HERE/'warm_gate.csv').read_text().splitlines()[0],flush=True)
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d);inputs(t)
        job(t,'clean',[4])
        job(t,'metered',[6,5])
