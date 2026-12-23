"""Exhaustive ranking with ties, arbitrary observed subset and every nonempty prefix."""
from itertools import product
def verify(n):
    trials=kept=pruned=top=bad=0
    wrong=None
    for raw in product((-1,0,1),repeat=n):
        order=sorted(range(n),key=lambda i:(-raw[i],i))
        for noise in product((-1,0,1),repeat=n):
            noisy=[(raw[i]+noise[i],-i)for i in range(n)]
            for mask in range(1,1<<n):
                scored=[i for i in order if mask>>i&1]
                feasible=set()
                for i in scored:
                    if all(noisy[i]>noisy[j]for j in feasible):feasible.add(i)
                strong=max(scored,key=noisy.__getitem__)
                assert strong in feasible
                for k in range(1,n+1):
                    actual=max(order[:k],key=noisy.__getitem__)
                    viable=feasible.intersection(scored[:k])
                    trials+=1
                    if actual in scored:
                        assert actual in viable
                        top+=1
                        if strong!=actual:
                            bad+=1
                            if wrong is None:wrong=raw,noise,scored,k,strong,actual
                    kept+=len(viable);pruned+=len(scored)-len(viable)
    print(n,trials,top,kept,pruned,bad,wrong)
if __name__=='__main__':
    print('items prefixes observed_winners admitted excluded errors_if_only_one first_counterexample')
    for n in (2,3,4,5):verify(n)
