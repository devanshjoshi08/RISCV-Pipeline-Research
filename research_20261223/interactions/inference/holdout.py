"""Preselected shape sensitivities for the single-core ggml schedule. No model or input claim."""
import sys,itertools
def recommended(k,size,kib):
    return next((n for n in (16,8,4,2) if (n+1)*k*size<=kib*896),16)
def dataset():
    for hs,k in itertools.product((0,1),(320,448,576,704,896,960,1152,1344,1664,1920,2304,2816,3584)):
        for x in (0,1):
            targets=sorted(set([16]+[recommended(k,2 if hs else 4,kib) for kib in (32,64)]))
            for nb in targets:
                yield (16,32,k,16,nb,k,hs,448*x,704*x,1216*x,1)
if __name__=='__main__':
    for i,x in enumerate(dataset()):print('holdout'+str(i),*x)
