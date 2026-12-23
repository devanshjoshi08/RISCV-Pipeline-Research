from run import *
if __name__=='__main__':
  print('suite,name,mode,entries,cap,misp,split,high,loads,stores,prim,second,hits,full,over,unique,peak,blocked,main,forward,attempts,groups,waiters,ab8,ab16,ab32,excess,maxline,waitAgain,q,prior,cycles',flush=True)
  launch('subsim',sys.argv[1],sys.argv[2],sys.argv[3:])
