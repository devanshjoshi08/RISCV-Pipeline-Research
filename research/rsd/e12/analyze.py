"""Check the E12 archive and report equal-workload cycle ratios and paired changes."""
from pathlib import Path
from statistics import geometric_mean
import sys
from run import CASES, PROGS, HERE, check, read


def main(path):
    data = read(path)
    rows = {(r['program'],r['memory'],r['predictor'],int(r['service']),int(r['saved_provider'])):r for r in data}
    memories = ('native','sweep')
    expected = {(p,m,*case) for p in PROGS for m in memories for case in CASES}
    check(len(rows)==len(data) and set(rows)==expected, 'E12 grid')
    ctrl = {(r['program'],r['memory'],r['predictor']):r for r in read(HERE.parent/'experiments/corrected/summary.csv')}
    refs = {r['program']:r for r in read(HERE/'branch_reference.csv')}
    control_count = 0
    for key, r in rows.items():
        p, mem, pred, service, saved = key
        b = refs[p]
        check(all(r[k]==b[k] for k in ('conditional','instructions','sha256')),key)
        check(int(b['jal_before_goal'])+int(b['jalr_before_goal'])==int(r['jumps_before_goal']),key)
        check(r['overflow']==r['unmatched']=='0' and int(r['peak'])<=32,key)
        check(int(r['serviced'])+int(r['pending'])==int(r['accepted']),key)
        check(int(r['direction_miss'])+int(r['target_miss'])<=int(r['conditional']),key)
        check(int(r['jump_miss_before_goal'])<=int(r['jumps_before_goal']),key)
        check((mem=='sweep')==(int(r['erases'])>0),key)
        check(int(r['tag'])==int(pred=='tagged'),key)
        if pred=='tagged':
            check(int(r['tag_train'])+int(r['provider_skipped'])==int(r['serviced']),key)
        if not service:
            c=ctrl[p,mem,pred]
            check(all(r[k]==c[k] for k in c.keys() & r.keys()),key)
            control_count+=1
    print(f'Passed {len(rows)} rows, including {control_count} exact archived controls.')
    print('Maximum queue depth',max(int(r['peak']) for r in data),'of 32')
    print('Total requests pending at termination',sum(int(r['pending']) for r in data))
    print('Names use the direction predictor followed by service mode and provider mode.')
    comparisons = [
        ('g10/0/0','tagged/0/0'), ('g10/0/0','g10/1/0'), ('g10/1/0','g10/2/0'),
        ('tagged/0/0','tagged/1/0'), ('tagged/1/0','tagged/1/1'), ('tagged/0/0','tagged/2/1'),
        ('g10/1/0','tagged/1/0'), ('g10/1/0','tagged/1/1'), ('g6/1/0','tagged/1/1'),
        ('pc/1/0','tagged/1/1'), ('g10/2/0','tagged/0/0'), ('g10/2/0','tagged/2/1'),
        ('g6/2/0','tagged/2/1'), ('pc/2/0','tagged/2/1')]

    for mem in memories:
        print('\nMemory', mem)
        def select(p,x):
            name,mode,saved=x.split('/')
            return rows[p,mem,name,int(mode),int(saved)]
        print('change in cycles, percent. Negative means the right-hand setting was faster.')
        print('from         to          ', *(f'{p:>15}' for p in PROGS), ' geometric mean')
        for a,b in comparisons:
            ratios=[int(select(p,b)['cycles'])/int(select(p,a)['cycles']) for p in PROGS]
            print(f'{a:<12} {b:<12}', *(f'{(v-1)*100:>+15.3f}' for v in ratios+[geometric_mean(ratios)]))
        ratios=[int(select(p,'tagged/1/1')['cycles'])/int(select(p,'g10/1/0')['cycles']) for p in PROGS]
        print('Primary tagged vs g10 ratio after omitting each program')
        for i, p in enumerate(PROGS):
            print(p, f'{geometric_mean(ratios[:i]+ratios[i+1:])-1:+.4%}')
        print('Tagged (1,1) versus the fastest observed (1,0) direct control per program')
        ratios=[]
        for p in PROGS:
            direct=min([select(p,v+'/1/0') for v in ('pc','g6','g10')],key=lambda x:int(x['cycles']))
            tag=select(p,'tagged/1/1')
            ratios.append(int(tag['cycles'])/int(direct['cycles']))
            print(p,direct['predictor'],direct['cycles'],tag['cycles'],f'{ratios[-1]-1:+.3%}',
                  'direction misses',direct['direction_miss'],tag['direction_miss'])
        print('Geometric mean',f'{geometric_mean(ratios)-1:+.3%}')
        print('Saved-provider choices changed and evictions among the single-service tests')
        for p in PROGS:
            r=select(p,'tagged/1/1')
            print(p,r['provider_changed'],r['provider_skipped'],'of',r['serviced'])
        print('Tagged single-service using the saved provider against queued fresh g10')
        print('program, conditional misses per thousand instructions, g10 then tagged')
        for p in PROGS:
            print(p,*[f"{1000*int(x['direction_miss'])/int(x['instructions']):.3f}"
                      for x in [select(p,'g10/1/0'),select(p,'tagged/1/1')]])


if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'summary.csv')
