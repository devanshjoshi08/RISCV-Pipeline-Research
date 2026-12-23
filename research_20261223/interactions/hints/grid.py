import sys,csv,statistics as st
if len(sys.argv)==1:
    s=open('screen.cpp').read()
    s=s[:s.index(' for(I d:{0,8})')]+''' for(I d:{0,3,7,8,12,15})for(I h=0;h<16;h++)arms.push_back({d,h,1});
 '''+s[s.index(' shuffle(arms'):]
    s=s.replace('array<I,3>lead={2,6,16}','array<I,1>lead={16}').replace('    if(rep&1)run<4>(data,path,steps,d,rep,gen);','').replace('    if(!(rep&1))run<4>(data,path,steps,d,rep,gen);','').replace('data[path[j]*16]=data[path[j]*16+8]=a+(b<<32);','for(I k=0;k<16;k++)data[path[j]*16+k]=a+(b<<32);')
    open('grid.tmp.cpp','w').write(s)
else:
    for f in sys.argv[1:]:
        d={}
        for x in csv.DictReader(open(f)):
            if x['chains']!='1':continue
            d.setdefault((int(x['demand']),int(x['hint'])),[]).append(int(x['ns'])/int(x['steps']))
        print(f)
        for i in [0,24,56,64,96,120]:print(i,*['%.2f'%st.median(d[i,j*8])for j in range(16)])
