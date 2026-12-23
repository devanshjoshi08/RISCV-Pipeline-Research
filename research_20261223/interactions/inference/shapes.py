import itertools,sys
def grid(which):
 if which=='discovery':
    for (mr,nr),k,order in itertools.product(((1,8),(4,8),(6,8),(1,16),(4,16)),(256,512,768,1024,1536,2048),(0,1)):
        for nc in (nr,2*nr,4*nr):
            yield (24,64,k,mr,nr,nc,order,0,0,0,1)
 if which=='packing':
    for mr,nr,k,nc,order in ((1,8,256,32,1),(1,8,512,16,1),(1,8,256,8,0),(4,8,512,16,1),(4,8,1024,16,1),(6,8,1024,32,1),(4,16,512,16,1),(1,16,512,32,0)):
        for wo,ao,co in ((0,0,0),(4,0,0),(16,48,32),(64*7,64*11,64*19),(4096,2048,1024)):
            yield (24,64,k,mr,nr,nc,order,wo,ao,co,31)
 if which=='vector':
    for nr,k in itertools.product((8,16),(512,1024,2048,4096,8192)):
        yield (1,256,k,1,nr,64,0,0,0,0,1)
if __name__=='__main__':
 for i,x in enumerate(grid(sys.argv[1])):print(sys.argv[1]+str(i),*x)
