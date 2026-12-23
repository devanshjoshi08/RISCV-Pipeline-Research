import itertools,sys
def grid(group):
 if group=='base':
    for half,k in itertools.product((0,1),(128,256,384,512,640,768,1024,1280,1536,2048,3072,4096)):
        yield (16,32,k,16,16,k,half,0,0,0,1)
 if group=='tile':
    for half,k in itertools.product((0,1),(512,768,1024,1536,2048)):
        for mb,nb,kc in ((16,16,k),(16,8,k),(8,8,k),(4,4,k),(16,4,k),(16,2,k),(16,16,256),(16,16,128),(8,8,256)):
            yield (16,32,k,mb,nb,kc,half,0,0,0,1)
 if group=='alias':
    for half,k in itertools.product((0,1),(512,768,1024,1536)):
        for wo,ao,co in ((0,0,0),(4,0,0),(16,32,48),(448,704,1216),(4096,2048,1024)):
            yield (16,32,k,16,16,k,half,wo,ao,co,31)
if __name__=='__main__':
 for i,x in enumerate(grid(sys.argv[1])):print(sys.argv[1]+str(i),*x)
