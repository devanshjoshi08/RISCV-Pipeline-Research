"""Independent comparison against the archived dense pilot. Run from audit/."""
import csv, math, statistics, pathlib, collections
parent=pathlib.Path('../frontier/select')
m=lambda r,c: statistics.mean(float(x[c]) for x in r)
def rows(f):
    with open(f) as fp:return list(csv.DictReader(fp))
def grouped(r,attrs):
    groups=collections.defaultdict(list)
    for x in r:groups[tuple(x[c] for c in attrs)].append(x)
    return groups
def dec(x):return round(x,7)
score=open('out_summary.csv','w')
s=csv.writer(score)
s.writerow('model scheme T batch tile n ideal wire spill resident wireP95 wireMax promptMean worstPrompt meanTail meanExact'.split())
adj=open('out_decode.csv','w')
a=csv.writer(adj)
a.writerow('model scheme T tile n same_prompt independent independent_wire independent_spill'.split())
logs=open('out_match.csv','w')
l=csv.writer(logs)
l.writerow('model scheme T tile n mismatches max_delta sparseRows sparseDiff sparseWin maxRatio1 maxRatio2 initialErr'.split())
for model,input_name,prefix in [('smol','out_gate',''),('qwen','out_qwen','q')]:
    r=rows(input_name+'.csv')
    data=rows(input_name+'.log')
    if len(data)!=28:continue
    ref=rows(parent/(prefix+'batch.csv'))
    extra=rows('out_controls_'+model+'.csv')
    assert len(rows('out_controls_'+model+'.log'))==12
    r+=extra
    by=['scheme','T','batch','tile']
    archive=grouped(ref,by)
    check=grouped(data,['scheme','T'])
    pos=lambda x:(x['series'],int(x['pos']))
    minlen={}
    for i,line in enumerate(open(parent/(prefix+'contexts.txt'))):
        n=int(line.split()[1])-1
        minlen[str(i%2)]=min(minlen.get(str(i%2),n),n)//4*4
    seq_fold={line.split()[0]:str(i%2) for i,line in enumerate(open(parent/(prefix+'contexts.txt')))}
    for g,grp in grouped(r,by).items():
        scm,T,b,tile=g
        if b=='1':
            pm=[m(e,'wire') for e in grouped(grp,['series']).values()]
        else:pm=[math.nan]
        wire=sorted(float(x['wire']) for x in grp)
        s.writerow([model,*g,len(grp),*[dec(m(grp,c)) for c in ['ideal','wire','spill','resident']],dec(wire[math.ceil(len(wire)*.95)-1]),max(wire),dec(statistics.mean(pm)),dec(max(pm)),dec(m(grp,'nextra')),dec(m(grp,'nexact'))])
        if g not in archive: continue
        if b=='1':
            prior={pos(x):x for x in archive[g]}
            assert set(prior)=={pos(x) for x in grp}
            assert len(prior)==len(grp)
            mismatch=sum(any(x[f]!=prior[pos(x)][f] for f in ['base','extra','nextra','nexact']) for x in grp)
            delta=max(abs(float(x['ideal'])-float(prior[pos(x)]['bpw'])) for x in grp)
            stat=check[scm,T]
            l.writerow([model,scm,T,tile,len(grp),mismatch,dec(delta),*[sum(int(x[f]) for x in stat) for f in ['sparse_rows','sparse_diff','sparse_winner_diff']],*[max(float(x[f]) for x in stat) for f in ['ratio1','ratio2']],sum(int(x['wrong_first']) for x in stat)])
        elif b=='4':
            q=[x for x in grp if int(x['pos'])<=minlen[x['fold']]]
            adjq=[x for x in archive[g] if int(x['pos'])+3<=minlen[seq_fold[x['series']]]]
            assert len(q)==len(adjq)==sum(minlen.values())
            a.writerow([model,scm,T,tile,len(q),dec(m(adjq,'bpw')),dec(m(q,'ideal')),dec(m(q,'wire')),dec(m(q,'spill'))])
score.close();adj.close();logs.close()
