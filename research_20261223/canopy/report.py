import csv,statistics
from pathlib import Path
from collections import defaultdict
D=Path(__file__).resolve().parent
def read(folder=D):
    for m in ('smol','qwen'):
        for shape in ('beam','binary'):
            panel=list(csv.DictReader((folder/f'{m}.{shape}.csv').open()))
            assert len(panel)==1040
            for r in panel:
                yield {k:v if k in ('model','shape','sampler')else int(v)for k,v in r.items()}
def main():
    bins=defaultdict(list)
    for r in read():
        bins[r['model'],r['shape'],r['sampler']].append(r)
        assert 1<=r['reached']<=r['context_union']<=r['tree_union']<=r['siblings']<=r['nodes']
        assert r['context_union']<=r['guarded']<=r['nodes']
    print('model shape method count mean(reached,sibling,union,context,guarded) max_guarded fraction_MAC(incl sparse) max_batch4 extra_percent_vs_peek')
    for k,t in bins.items():
        avg=lambda key:statistics.mean(r[key]for r in t)
        # Work includes projecting every witness against all N rows, even leaves.
        ratio=statistics.mean(r['guarded']/r['nodes']+r['rows']/r['vocab']for r in t)
        max_pad=statistics.mean(max(u['guarded']for u in t if u['prefix']==r['prefix'] and u['draw']==r['draw'] and u['context']//4==r['context']//4)for r in t)
        print(*k,len(t),*(round(avg(j),3)for j in ['reached','siblings','tree_union','context_union','guarded']),max(r['guarded']for r in t),round(ratio,4),round(max_pad,3),round((avg('guarded')/avg('context_union')-1)*100,2))
if __name__=='__main__':main()
