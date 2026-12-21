"""Sparse fixed byte for a 32-input TAGE bank. No trace or simulation input."""
import random, json
def vectors():
    rng=random.Random(1)
    weights=[x for x in range(1,256) if bin(x).count('1')<=2]+[7,56,193,74]
    for _ in range(10000):
        remaining=weights[:]
        rng.shuffle(remaining)
        D=[0]*64
        phase=[0]*76
        used={0}
        for j in reversed(range(24,64)):
            for d in remaining:
                c=d^phase[j+12]
                if d not in used and c not in used:
                    D[j]=d
                    phase[j]=c
                    used.update([d,c])
                    remaining.remove(d)
                    break
            else:
                break
        if not remaining:
            assert len(used)==69
            shuffle=D[24:]
            random.Random(2).shuffle(shuffle)
            return dict(stride=[1<<(i//5) if i%5==0 else 0 for i in range(40)],
                        code=D[24:], shuffled=shuffle)
    raise RuntimeError('insufficient search')
if __name__=='__main__':print(json.dumps(vectors(),indent=None))
