"""Validate the preselected six-program comparison, without tuning on its results."""
from pathlib import Path
from statistics import geometric_mean
import sys
from run import HERE, check, read


def main(path):
    cases = read(path)
    rows = {(r['program'],r['memory'],r['predictor']): r for r in cases}
    refs = {r['program']:r for r in read(HERE/'branch_holdout.csv')}
    programs = {r['program']:r['hex_sha256'] for r in read(HERE.parent/'holdout/manifest.csv')}
    check(len(rows)==len(cases)==36 and set(programs)==set(refs), 'holdout grid')
    print('Passed',len(cases),'rows. Maximum queue depth',max(int(r['peak']) for r in cases),'of 32.')
    print('Total requests pending at termination',sum(int(r['pending']) for r in cases))
    for memory in ('native','sweep'):
        print(memory)
        print('program g10_cycles tagged_cycles change g10_dir_errors tagged_dir_errors g10_jump_errors tagged_jump_errors g10_ic_events tagged_ic_events')
        ratios=[]
        for name,sha in programs.items():
            g = rows[name,memory,'g10']
            t = rows[name,memory,'tagged']
            reference = refs[name]
            group = (g,t) if memory=='sweep' else (g,t,rows[name,memory,'pc'],rows[name,memory,'g6'])
            for r in group:
                check(int(r['tag'])==int(r is t), name)
                check(int(r['direction_miss'])+int(r['target_miss'])<=int(r['conditional']),name)
                check(int(r['jump_miss_before_goal'])<=int(r['jumps_before_goal']),name)
                check(r['service']=='1' and r['saved_provider']==str(int(r is t)), name)
                check(r['sha256']==sha==reference['sha256'], name)
                check(r['instructions']==reference['instructions'] and r['conditional']==reference['conditional'], name)
                check(int(r['jumps_before_goal'])==int(reference['jal_before_goal'])+int(reference['jalr_before_goal']),name)
                check(int(r['accepted'])==int(r['serviced'])+int(r['pending']), name)
                check(r['overflow']==r['unmatched']=='0' and int(r['peak'])<=32, name)
                check((memory=='sweep')==(int(r['erases'])>0), name)
            check(int(t['tag_train'])+int(t['provider_skipped'])==int(t['serviced']), name)
            ratios.append(int(t['cycles'])/int(g['cycles']))
            print(name, g['cycles'], t['cycles'], f'{ratios[-1]-1:+.4%}',
                  g['direction_miss'], t['direction_miss'], g['jump_miss_before_goal'], t['jump_miss_before_goal'],
                  g['icache_miss_events'], t['icache_miss_events'])
        print('Tagged wins/ties/losses',sum(r<1 for r in ratios),sum(r==1 for r in ratios),sum(r>1 for r in ratios))
        print('Geometric mean cycle change',f'{geometric_mean(ratios)-1:+.4%}')
        print('Leave-one-out range',*(f'{op(geometric_mean(ratios[:i]+ratios[i+1:]) for i in range(6))-1:+.4%}'
                                      for op in (min,max)))

    print('Native six-program comparison, tagged against each direct model')
    for model in ('pc','g6','g10','fastest'):
        ratios=[]
        for name in programs:
            options = ('pc','g6','g10') if model=='fastest' else (model,)
            direct=min((rows[name,'native',key] for key in options),key=lambda r:int(r['cycles']))
            candidate=rows[name,'native','tagged']
            ratios.append(int(candidate['cycles'])/int(direct['cycles']))
            if model=='fastest':
                print(name,direct['predictor'],direct['cycles'],candidate['cycles'],f'{ratios[-1]-1:+.4%}',
                      'direction misses',direct['direction_miss'],candidate['direction_miss'])
        omit=[geometric_mean(ratios[:i]+ratios[i+1:])-1 for i in range(len(ratios))]
        print(model,'Tagged wins/ties/losses',sum(r<1 for r in ratios),sum(r==1 for r in ratios),sum(r>1 for r in ratios),
              'geometric mean',f'{geometric_mean(ratios)-1:+.4%}',
              'leave-one-out range',f'{min(omit):+.4%}',f'{max(omit):+.4%}',
              'at least 1% fewer cycles',sum(r<=0.99 for r in ratios))


if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'holdout.csv')
