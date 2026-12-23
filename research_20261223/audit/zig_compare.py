from warm_gate import *
def diff(k,x,y):
    if x==y:return
    if type(x)==list:
        for n,(a,b) in enumerate(zip(x,y,strict=True)):diff(k+'.'+str(n),a,b)
    elif type(x)==dict:
        assert set(x)==set(y)
        for i in x:diff(k+'.'+i,x[i],y[i])
    else:print(k,x,y)
if __name__=='__main__':
    if Path('zig0.json').exists() and Path('zig1.json').exists():diff('roi',json.load(open('zig0.json')),json.load(open('zig1.json')))
