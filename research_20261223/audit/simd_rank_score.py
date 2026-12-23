import csv,sys
r={(x['profile'],x['trace']):x for x in csv.DictReader(open('simd_rank.csv'))}
traces=['media_0_0','fp_2_0','compress_0_0','web_0_0']
assert len(r)==2*len(traces)
fields=['directMiss','heldMiss','directCycles','heldCycles']
w=csv.writer(sys.stdout,lineterminator='\n');w.writerow(['trace',*[f+'Gap' for f in fields],'errorsFlip','cyclesFlip','pipChanged','runltsChanged'])
for name in traces+['pooled']:
    def s(p,f):return sum(int(r[(p,t)][f]) for t in traces if t==name or name=='pooled')
    diff=[s('pip',f)-s('runlts',f) for f in fields]
    w.writerow([name,*diff,int(diff[0]*diff[1]<0),int(diff[2]*diff[3]<0),s('pip','changed'),s('runlts','changed')])
