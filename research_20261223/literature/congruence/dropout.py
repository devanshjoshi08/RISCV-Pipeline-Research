from onehot import *
def program(r):return r['name'].split('.')[0]
def assess(rows,label):
    frozen=solve(rows,True)
    print(label,'full',len(rows),len(frozen),output(frozen),sep=',',flush=True)
    claimed=set(frozen)
    for name in sorted({program(r)for r in rows}):
        subset=[r for r in rows if program(r)!=name]
        reduced=solve(subset,True)
        lost={t:frozen[t]for t in frozen if t not in reduced}
        assert reduced.items() <= frozen.items()
        claimed.difference_update(lost)
        print(label,name,len(subset),len(reduced),output(lost),sep=',',flush=True)
    print(label,'survives_each',len(rows),len(claimed),output({t:frozen[t]for t in claimed}),sep=',',flush=True)
if __name__=='__main__':
    print('model,excluded_program,rows,remaining,lost_if_excluded_or_set_if_summary')
    assess(spec(),'all')
    assert (W/'robust.csv').stat().st_size>0
    assess([r for r in csv.DictReader((W/'replay.csv').open())if int(r['mask'])==0],'protected')
